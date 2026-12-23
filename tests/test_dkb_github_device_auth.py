from __future__ import annotations

import unittest
from unittest.mock import patch

from tools.dkb_github_device_auth import (
    DeviceAuthError,
    _require_token_pair,
    get_access_token,
)


class MemoryTokenStore:
    def __init__(self, value):
        self.value = value
        self.saved = []

    def load(self):
        return dict(self.value)

    def save(self, value):
        self.value = dict(value)
        self.saved.append(dict(value))


class GitHubDeviceAuthTests(unittest.TestCase):
    def test_requires_rotating_expiring_token_pair(self):
        with self.assertRaisesRegex(DeviceAuthError, "both access and refresh"):
            _require_token_pair({"access_token": "ghu_access"}, now=100)

    def test_requires_expiry_metadata(self):
        with self.assertRaisesRegex(DeviceAuthError, "expiry metadata"):
            _require_token_pair({
                "access_token": "ghu_access",
                "refresh_token": "ghr_refresh",
                "expires_in": "28800",
                "refresh_token_expires_in": 15897600,
            }, now=100)

    def test_returns_unexpired_access_token_without_refresh(self):
        store = MemoryTokenStore({
            "access_token": "ghu_current",
            "refresh_token": "ghr_current",
            "access_expires_at": 1000,
            "refresh_expires_at": 10000,
        })
        with patch("tools.dkb_github_device_auth._post_form") as request:
            self.assertEqual(get_access_token(store, now=500), "ghu_current")
        request.assert_not_called()

    def test_refresh_rotates_and_persists_both_tokens(self):
        store = MemoryTokenStore({
            "access_token": "ghu_old",
            "refresh_token": "ghr_old",
            "access_expires_at": 100,
            "refresh_expires_at": 10000,
        })
        response = {
            "access_token": "ghu_new",
            "refresh_token": "ghr_new",
            "expires_in": 28800,
            "refresh_token_expires_in": 15897600,
            "token_type": "bearer",
        }
        with patch("tools.dkb_github_device_auth._post_form", return_value=response) as request:
            token = get_access_token(store, now=200)
        self.assertEqual(token, "ghu_new")
        self.assertEqual(store.value["refresh_token"], "ghr_new")
        self.assertEqual(store.value["access_expires_at"], 29000)
        self.assertEqual(len(store.saved), 1)
        self.assertEqual(request.call_args.args[0], "https://github.com/login/oauth/access_token")
        self.assertNotIn("client_secret", request.call_args.args[1])

    def test_expired_refresh_token_requires_new_device_login(self):
        store = MemoryTokenStore({
            "access_token": "ghu_old",
            "refresh_token": "ghr_old",
            "access_expires_at": 100,
            "refresh_expires_at": 150,
        })
        with self.assertRaisesRegex(DeviceAuthError, "refresh token expired"):
            get_access_token(store, now=200)


if __name__ == "__main__":
    unittest.main()
