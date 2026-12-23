#!/usr/bin/env python3
"""GitHub App Device Flow authentication for the DKB local transport.

Only the public GitHub App Client ID is embedded. No client secret or App
private key is used on the workstation. Refresh-token state is protected with
Windows DPAPI for the current Windows user.
"""
from __future__ import annotations

import argparse
import ctypes
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import webbrowser
from ctypes import wintypes
from pathlib import Path
from typing import Any

CLIENT_ID = "Iv23lilArzx9SXGbUY1Y"
DEVICE_CODE_URL = "https://github.com/login/device/code"
TOKEN_URL = "https://github.com/login/oauth/access_token"
DEVICE_GRANT = "urn:ietf:params:oauth:grant-type:device_code"
TOKEN_FILENAME = "github-device-token.dpapi"
DPAPI_ENTROPY = b"DKB-AE-GITHUB-DEVICE-AUTH-v1"
REQUEST_TIMEOUT_SECONDS = 20
REFRESH_SKEW_SECONDS = 120


class DeviceAuthError(RuntimeError):
    """Raised when GitHub Device Flow or local token protection fails."""


class DATA_BLOB(ctypes.Structure):
    _fields_ = [("cbData", wintypes.DWORD), ("pbData", ctypes.POINTER(ctypes.c_byte))]


def _blob(data: bytes) -> tuple[DATA_BLOB, Any]:
    buffer = ctypes.create_string_buffer(data, len(data))
    return DATA_BLOB(len(data), ctypes.cast(buffer, ctypes.POINTER(ctypes.c_byte))), buffer


def _dpapi_transform(data: bytes, *, decrypt: bool) -> bytes:
    if os.name != "nt":
        raise DeviceAuthError("GitHub token storage is supported only on Windows (DPAPI).")
    crypt32 = ctypes.WinDLL("crypt32", use_last_error=True)
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    source, source_buffer = _blob(data)
    entropy, entropy_buffer = _blob(DPAPI_ENTROPY)
    output = DATA_BLOB()
    flags = 0x1  # CRYPTPROTECT_UI_FORBIDDEN
    if decrypt:
        ok = crypt32.CryptUnprotectData(
            ctypes.byref(source), None, ctypes.byref(entropy), None, None,
            flags, ctypes.byref(output)
        )
    else:
        ok = crypt32.CryptProtectData(
            ctypes.byref(source), "DKB Autonomous Engine GitHub token",
            ctypes.byref(entropy), None, None, flags, ctypes.byref(output)
        )
    # Keep input buffers alive for the duration of the Win32 call.
    _ = source_buffer, entropy_buffer
    if not ok:
        raise DeviceAuthError(f"Windows DPAPI operation failed (error {ctypes.get_last_error()}).")
    try:
        return ctypes.string_at(output.pbData, output.cbData)
    finally:
        kernel32.LocalFree(output.pbData)


class DpapiTokenStore:
    """Stores the complete rotating token pair encrypted for the current user."""

    def __init__(self, path: Path | None = None) -> None:
        local_app_data = os.environ.get("LOCALAPPDATA")
        if path is None:
            if not local_app_data:
                raise DeviceAuthError("LOCALAPPDATA is not set; run this tool in a Windows user session.")
            path = Path(local_app_data) / "DaciaKnowledgeBase" / "auth" / TOKEN_FILENAME
        self.path = path

    def save(self, token_state: dict[str, Any]) -> None:
        payload = json.dumps(token_state, separators=(",", ":"), sort_keys=True).encode("utf-8")
        protected = _dpapi_transform(payload, decrypt=False)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.path.with_name(self.path.name + ".tmp")
        try:
            with temporary.open("wb") as handle:
                handle.write(protected)
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(temporary, self.path)
        finally:
            if temporary.exists():
                temporary.unlink()

    def load(self) -> dict[str, Any]:
        if self.path.is_symlink() or not self.path.is_file():
            raise DeviceAuthError("No protected GitHub token is stored; run the login command.")
        try:
            payload = _dpapi_transform(self.path.read_bytes(), decrypt=True)
            value = json.loads(payload.decode("utf-8"))
        except (OSError, UnicodeError, json.JSONDecodeError) as exc:
            raise DeviceAuthError(f"Protected GitHub token state is unreadable: {exc}") from exc
        if not isinstance(value, dict):
            raise DeviceAuthError("Protected GitHub token state has an invalid shape.")
        if not all(isinstance(value.get(key), str) and value[key] for key in ("access_token", "refresh_token")):
            raise DeviceAuthError("Protected GitHub token state is incomplete; authenticate again.")
        if not all(type(value.get(key)) is int for key in ("access_expires_at", "refresh_expires_at")):
            raise DeviceAuthError("Protected GitHub token expiry metadata is invalid.")
        return value

    def clear(self) -> None:
        if self.path.is_symlink():
            raise DeviceAuthError("Refusing to remove a symbolic-link token path.")
        self.path.unlink(missing_ok=True)


def _post_form(url: str, values: dict[str, str]) -> dict[str, Any]:
    body = urllib.parse.urlencode(values).encode("ascii")
    request = urllib.request.Request(
        url,
        data=body,
        headers={
            "Accept": "application/json",
            "Content-Type": "application/x-www-form-urlencoded",
            "User-Agent": "Dacia-Knowledge-Base-AE",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=REQUEST_TIMEOUT_SECONDS) as response:
            payload = response.read()
    except urllib.error.HTTPError as exc:
        payload = exc.read()
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise DeviceAuthError(f"GitHub authentication request failed: {exc}") from exc
    try:
        result = json.loads(payload.decode("utf-8"))
    except (UnicodeError, json.JSONDecodeError) as exc:
        raise DeviceAuthError("GitHub returned an unreadable authentication response.") from exc
    if not isinstance(result, dict):
        raise DeviceAuthError("GitHub returned an invalid authentication response.")
    return result


def _require_token_pair(response: dict[str, Any], *, now: int | None = None) -> dict[str, Any]:
    current = int(time.time()) if now is None else now
    access = response.get("access_token")
    refresh = response.get("refresh_token")
    expires = response.get("expires_in")
    refresh_expires = response.get("refresh_token_expires_in")
    if not isinstance(access, str) or not access or not isinstance(refresh, str) or not refresh:
        raise DeviceAuthError("GitHub did not return both access and refresh tokens; refusing non-renewable auth.")
    if type(expires) is not int or type(refresh_expires) is not int or expires <= 0 or refresh_expires <= 0:
        raise DeviceAuthError("GitHub did not return valid expiring-token metadata.")
    return {
        "access_token": access,
        "refresh_token": refresh,
        "access_expires_at": current + expires,
        "refresh_expires_at": current + refresh_expires,
        "token_type": response.get("token_type", "bearer"),
    }


def login(store: DpapiTokenStore, *, open_browser: bool = True, poll: bool = True) -> dict[str, Any]:
    device = _post_form(DEVICE_CODE_URL, {"client_id": CLIENT_ID, "scope": "offline_access"})
    required = ("device_code", "user_code", "verification_uri", "expires_in", "interval")
    if any(not device.get(key) for key in required):
        if device.get("error") == "device_flow_disabled":
            raise DeviceAuthError("GitHub Device Flow is disabled in the GitHub App settings.")
        raise DeviceAuthError(f"GitHub could not start Device Flow: {device.get('error', 'invalid response')}")
    device_code = str(device["device_code"])
    user_code = str(device["user_code"])
    verification_uri = str(device["verification_uri"])
    expires_in = int(device["expires_in"])
    interval = max(5, int(device["interval"]))
    print(f"Open: {verification_uri}")
    print(f"Enter code: {user_code}")
    if open_browser:
        webbrowser.open(verification_uri)
    if not poll:
        return {"verification_uri": verification_uri, "user_code": user_code, "expires_in": expires_in}

    deadline = time.monotonic() + expires_in
    while time.monotonic() < deadline:
        time.sleep(interval)
        response = _post_form(TOKEN_URL, {
            "client_id": CLIENT_ID,
            "device_code": device_code,
            "grant_type": DEVICE_GRANT,
        })
        error = response.get("error")
        if error == "authorization_pending":
            continue
        if error == "slow_down":
            interval = max(interval + 5, int(response.get("interval", interval + 5)))
            continue
        if error:
            if error == "expired_token":
                raise DeviceAuthError("Device code expired; start login again.")
            if error == "access_denied":
                raise DeviceAuthError("GitHub authorization was denied.")
            raise DeviceAuthError(f"GitHub Device Flow failed: {error}")
        store.save(_require_token_pair(response))
        print("GitHub authorization saved securely with Windows DPAPI.")
        return {"status": "authorized"}
    raise DeviceAuthError("Device code expired before authorization completed; start login again.")


def get_access_token(store: DpapiTokenStore, *, now: int | None = None) -> str:
    current = int(time.time()) if now is None else now
    state = store.load()
    if state["access_expires_at"] > current + REFRESH_SKEW_SECONDS:
        return state["access_token"]
    if state["refresh_expires_at"] <= current:
        raise DeviceAuthError("GitHub refresh token expired; run login again.")
    response = _post_form(TOKEN_URL, {
        "client_id": CLIENT_ID,
        "grant_type": "refresh_token",
        "refresh_token": state["refresh_token"],
    })
    if response.get("error"):
        raise DeviceAuthError(f"GitHub token refresh failed: {response['error']}; run login again.")
    rotated = _require_token_pair(response, now=current)
    store.save(rotated)
    return rotated["access_token"]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Secure GitHub App Device Flow for DKB local transport.")
    parser.add_argument("command", choices=("login", "check", "logout"))
    parser.add_argument("--no-browser", action="store_true", help="Print the verification URL without opening it.")
    args = parser.parse_args(argv)
    try:
        store = DpapiTokenStore()
        if args.command == "login":
            login(store, open_browser=not args.no_browser)
        elif args.command == "check":
            token = get_access_token(store)
            # Never print the token or its prefix.
            del token
            print("GitHub authentication is valid and securely stored.")
        else:
            store.clear()
            print("Local GitHub authentication removed.")
    except DeviceAuthError as exc:
        print(f"Authentication error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
