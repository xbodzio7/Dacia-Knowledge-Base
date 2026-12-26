#!/usr/bin/env python3
"""Credential-isolated GitHub Actions artifact transport for the local DKB worker.

The transport, not Ollama, owns GitHub credentials. It accepts only task
artifacts from successful workflow runs on main, verifies the GitHub artifact
archive digest before extraction, and submits candidate-only results in a new
branch/PR. It never writes master data or executes commands from task JSON.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import io
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path, PurePosixPath
from typing import Any

try:
    from tools.dkb_github_device_auth import DeviceAuthError, DpapiTokenStore, get_access_token
    from tools.dkb_ae_artifact_provenance import validate_receipt_payload
except ModuleNotFoundError:  # direct execution from tools/
    from dkb_github_device_auth import DeviceAuthError, DpapiTokenStore, get_access_token
    from dkb_ae_artifact_provenance import validate_receipt_payload

API_ROOT = "https://api.github.com"
REPOSITORY = "xbodzio7/Dacia-Knowledge-Base"
ARTIFACT_PREFIX = "DKB_AE_Local_Task_"
ARTIFACT_NAME_RE = re.compile(r"^DKB_AE_Local_Task_([a-z0-9][a-z0-9_-]{2,79})$")
TASK_ID_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{2,79}$")
PAGE_FILE_RE = re.compile(r"^page-\d{2,3}\.candidates\.json$")
MAX_ARCHIVE_BYTES = 500 * 1024 * 1024
MAX_ARCHIVE_FILES = 2000
MAX_UNPACKED_BYTES = 500 * 1024 * 1024
MAX_RESULT_FILE_BYTES = 10 * 1024 * 1024


class TransportError(RuntimeError):
    """Raised when a remote task or result violates the transport contract."""


def _request(path: str, token: str, *, method: str = "GET", payload: dict[str, Any] | None = None,
             accept: str = "application/vnd.github+json") -> bytes:
    if not path.startswith("/") or path.startswith("//") or ".." in PurePosixPath(path).parts:
        raise TransportError("GitHub API path is not a safe repository API path")
    data = None if payload is None else json.dumps(payload, separators=(",", ":")).encode("utf-8")
    headers = {
        "Accept": accept,
        "Authorization": f"Bearer {token}",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "DKB-AE-local-transport",
    }
    if data is not None:
        headers["Content-Type"] = "application/json"
    request = urllib.request.Request(API_ROOT + path, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            result = response.read(MAX_ARCHIVE_BYTES + 1)
    except urllib.error.HTTPError as exc:
        detail = exc.read(2000).decode("utf-8", errors="replace")
        raise TransportError(f"GitHub API returned HTTP {exc.code}: {detail}") from exc
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise TransportError(f"GitHub API request failed: {exc}") from exc
    if len(result) > MAX_ARCHIVE_BYTES:
        raise TransportError("GitHub response exceeds the transport size limit")
    return result


def _json_request(path: str, token: str, *, method: str = "GET",
                  payload: dict[str, Any] | None = None) -> dict[str, Any]:
    raw = _request(path, token, method=method, payload=payload)
    try:
        value = json.loads(raw.decode("utf-8"))
    except (UnicodeError, json.JSONDecodeError) as exc:
        raise TransportError("GitHub API returned invalid JSON") from exc
    if not isinstance(value, dict):
        raise TransportError("GitHub API response must be a JSON object")
    return value


def list_available_tasks(token: str) -> list[dict[str, Any]]:
    """Return only non-expired task artifacts attached to successful main runs."""
    response = _json_request(f"/repos/{REPOSITORY}/actions/artifacts?per_page=100", token)
    artifacts = response.get("artifacts")
    if not isinstance(artifacts, list):
        raise TransportError("GitHub artifact listing has an invalid shape")
    available = []
    for item in artifacts:
        if not isinstance(item, dict) or item.get("expired") is True:
            continue
        name = item.get("name")
        match = ARTIFACT_NAME_RE.fullmatch(name) if isinstance(name, str) else None
        if not match:
            continue
        run_info = item.get("workflow_run")
        if not isinstance(run_info, dict) or type(run_info.get("id")) is not int:
            continue
        run = _json_request(f"/repos/{REPOSITORY}/actions/runs/{run_info['id']}", token)
        if (run.get("status") != "completed" or run.get("conclusion") != "success"
                or run.get("head_branch") != "main" or run.get("head_sha") != run_info.get("head_sha")):
            continue
        digest = item.get("digest")
        if not isinstance(digest, str) or not re.fullmatch(r"sha256:[0-9a-f]{64}", digest):
            continue
        available.append({
            "task_id": match.group(1),
            "artifact_id": item.get("id"),
            "artifact_name": name,
            "artifact_digest": digest,
            "origin_run_id": run_info["id"],
            "origin_run_sha": run.get("head_sha"),
            "origin_run_url": run.get("html_url"),
        })
    return sorted(available, key=lambda value: value["task_id"])


def _safe_archive_members(archive: zipfile.ZipFile) -> list[zipfile.ZipInfo]:
    entries = archive.infolist()
    if not entries or len(entries) > MAX_ARCHIVE_FILES:
        raise TransportError("Task artifact has an invalid number of archive members")
    seen: set[str] = set()
    total = 0
    for entry in entries:
        name = entry.filename
        path = PurePosixPath(name)
        raw_parts = name.rstrip("/").split("/")
        mode = (entry.external_attr >> 16) & 0xFFFF
        if (not name or name.startswith("/") or "\\" in name or "\x00" in name
                or re.match(r"^[A-Za-z]:", name)
                or any(part in {"", ".", ".."} or part.endswith((".", " ")) or ":" in part for part in raw_parts)
                or path.is_absolute() or name in seen or (mode & 0o170000) == 0o120000):
            raise TransportError("Task artifact contains an unsafe, duplicate or symbolic-link path")
        seen.add(name)
        if entry.is_dir():
            continue
        total += entry.file_size
        if entry.file_size < 0 or total > MAX_UNPACKED_BYTES:
            raise TransportError("Task artifact exceeds the unpacked size limit")
    return entries


def _validate_bundle_file_set(names: set[str]) -> None:
    if not {"task.json", "input/manifest.json", "input/provenance-receipt.json"}.issubset(names):
        raise TransportError("Task artifact is missing task.json, input/manifest.json or its trusted provenance receipt")
    page_files = {name for name in names if re.fullmatch(r"input/page-text/page-\d{2,3}\.txt", name)}
    if not page_files:
        raise TransportError("Task artifact contains no retained page-text files")
    allowed = {"task.json", "input/manifest.json", "input/provenance-receipt.json"} | page_files
    if names != allowed:
        raise TransportError("Task artifact contains files outside the task input allowlist")


def fetch_task(token: str, task_id: str, work_root: Path) -> dict[str, Any]:
    if not isinstance(task_id, str) or not TASK_ID_RE.fullmatch(task_id):
        raise TransportError("task_id is not a safe identifier")
    matches = [item for item in list_available_tasks(token) if item["task_id"] == task_id]
    if len(matches) != 1:
        raise TransportError("No unique eligible task artifact was found for this task_id")
    item = matches[0]
    metadata = _json_request(f"/repos/{REPOSITORY}/actions/artifacts/{item['artifact_id']}", token)
    if (metadata.get("name") != item["artifact_name"] or metadata.get("expired") is True
            or metadata.get("digest") != item["artifact_digest"]):
        raise TransportError("Task artifact metadata changed after discovery")
    archive_bytes = _request(
        f"/repos/{REPOSITORY}/actions/artifacts/{item['artifact_id']}/zip",
        token,
        accept="application/vnd.github+json",
    )
    if hashlib.sha256(archive_bytes).hexdigest() != item["artifact_digest"].removeprefix("sha256:"):
        raise TransportError("Downloaded task ZIP does not match the GitHub API artifact digest")
    try:
        archive = zipfile.ZipFile(io.BytesIO(archive_bytes))
    except zipfile.BadZipFile as exc:
        raise TransportError("Task artifact is not a valid ZIP archive") from exc
    with archive:
        entries = _safe_archive_members(archive)
        files = [entry for entry in entries if not entry.is_dir()]
        _validate_bundle_file_set({entry.filename for entry in files})
        target = (work_root.resolve() / "remote-tasks" / task_id).resolve()
        root = work_root.resolve()
        if root not in target.parents:
            raise TransportError("Task extraction target escapes the worker root")
        if target.exists():
            raise TransportError("Task bundle already exists; refusing to overwrite immutable inputs")
        target.mkdir(parents=True, exist_ok=False)
        for entry in files:
            destination = (target / PurePosixPath(entry.filename)).resolve()
            if target not in destination.parents:
                raise TransportError("Task archive path escapes the extraction directory")
            destination.parent.mkdir(parents=True, exist_ok=True)
            data = archive.read(entry)
            if len(data) != entry.file_size:
                raise TransportError("Task archive member size changed during extraction")
            destination.write_bytes(data)
    task_path = target / "task.json"
    try:
        task = json.loads(task_path.read_text(encoding="utf-8"))
        manifest = json.loads((target / "input/manifest.json").read_text(encoding="utf-8"))
        source_receipt = json.loads((target / "input/provenance-receipt.json").read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise TransportError("Task JSON or input manifest is invalid") from exc
    if not isinstance(task, dict) or not isinstance(manifest, dict) or not isinstance(source_receipt, dict):
        raise TransportError("Task JSON, input manifest and provenance receipt must be objects")
    receipt_path = manifest.get("provenance_receipt_path")
    expected_receipt_sha = manifest.get("provenance_receipt_sha256")
    if (not isinstance(receipt_path, str)
            or not receipt_path.startswith("data/source_intake/verified_input_bundle_receipts/")
            or "\\" in receipt_path
            or any(part in {"", ".", ".."} for part in PurePosixPath(receipt_path).parts)
            or not isinstance(expected_receipt_sha, str)
            or not re.fullmatch(r"[0-9a-f]{64}", expected_receipt_sha)):
        raise TransportError("Input manifest does not declare a safe canonical receipt path and SHA-256")
    if (not isinstance(source_receipt.get("source_code"), str)
            or not re.fullmatch(r"[a-z0-9][a-z0-9_-]{2,100}", source_receipt["source_code"])
            or type(source_receipt.get("origin_artifact_id")) is not int
            or source_receipt["origin_artifact_id"] < 1):
        raise TransportError("Source receipt identity is invalid")
    canonical_response = _json_request(
        f"/repos/{REPOSITORY}/contents/{urllib.parse.quote(receipt_path, safe='/')}?ref=main", token
    )
    if canonical_response.get("encoding") != "base64" or not isinstance(canonical_response.get("content"), str):
        raise TransportError("Canonical source provenance receipt could not be retrieved from main")
    try:
        canonical_content = re.sub(r"\s+", "", canonical_response["content"])
        canonical_receipt = json.loads(base64.b64decode(canonical_content, validate=True).decode("utf-8"))
    except (ValueError, UnicodeError, json.JSONDecodeError) as exc:
        raise TransportError("Canonical source provenance receipt from main is invalid") from exc
    if (not isinstance(canonical_receipt, dict)
            or canonical_receipt.get("receipt_sha256") != source_receipt.get("receipt_sha256")
            or source_receipt.get("receipt_sha256") != expected_receipt_sha):
        raise TransportError("Task artifact source receipt does not match the canonical main-branch receipt")
    try:
        validate_receipt_payload(source_receipt)
    except ValueError as exc:
        raise TransportError(f"Source provenance receipt is invalid: {exc}") from exc
    receipt_identity = {
        "source_code": source_receipt.get("source_code"),
        "source_sha256": source_receipt.get("source_sha256"),
        "source_path": source_receipt.get("source_path"),
        "document_date": source_receipt.get("document_date"),
        "market": source_receipt.get("market"),
        "page_count": source_receipt.get("page_count"),
        "origin_artifact_id": source_receipt.get("origin_artifact_id"),
        "artifact_sha256": str(source_receipt.get("origin_artifact_digest", "")).removeprefix("sha256:"),
    }
    if any(manifest.get(key) != value for key, value in receipt_identity.items()):
        raise TransportError("Input manifest does not match the canonical source provenance receipt")
    for page in source_receipt["page_text_files"]:
        page_path = target / "input/page-text" / page["file"]
        if not page_path.is_file():
            raise TransportError(f"Provenance receipt page text is missing: {page['file']}")
        raw_page = page_path.read_bytes()
        if len(raw_page) != page["size_bytes"] or hashlib.sha256(raw_page).hexdigest() != page["sha256"]:
            raise TransportError(f"Retained page text failed its trusted receipt hash: {page['file']}")
    required = {"schema_version", "kind", "task_id", "manifest", "page_text_dir", "output_dir", "pages"}
    if set(task) - (required | {"model", "timeout_seconds"}) or required - set(task):
        raise TransportError("Task JSON does not match the strict local worker contract")
    if task.get("schema_version") != 1 or task.get("kind") != "dkb_local_ollama_task" or task.get("task_id") != task_id:
        raise TransportError("Task JSON identity or schema does not match the artifact name")
    pages = task.get("pages")
    if not isinstance(pages, list) or not pages or any(type(page) is not int or page < 1 for page in pages):
        raise TransportError("Task page list is invalid")
    expected = {f"input/page-text/page-{page:02d}.txt" for page in pages}
    actual = {entry.filename for entry in files if entry.filename.startswith("input/page-text/")}
    trusted_inventory = {"input/page-text/" + entry["file"] for entry in source_receipt["page_text_files"]}
    if actual != trusted_inventory or not expected.issubset(actual):
        raise TransportError("Task page list or retained page-text inventory does not match the trusted receipt")
    origin_path = target / "transport-origin.json"
    origin_path.write_text(json.dumps(item, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    # Bind the task paths to this immutable task directory; the worker receives no credentials.
    task.update({
        "manifest": f"remote-tasks/{task_id}/input/manifest.json",
        "page_text_dir": f"remote-tasks/{task_id}/input/page-text",
        "output_dir": f"remote-tasks/{task_id}/candidates",
    })
    inbox = work_root.resolve() / "agent-inbox"
    inbox.mkdir(parents=True, exist_ok=True)
    inbox_file = inbox / f"{task_id}.json"
    if inbox_file.exists():
        raise TransportError("Task inbox entry already exists; refusing to overwrite it")
    inbox_file.write_text(json.dumps(task, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {**item, "task_file": str(inbox_file), "work_directory": str(target), "input_manifest_sha256": hashlib.sha256((target / "input/manifest.json").read_bytes()).hexdigest()}


def _candidate_payloads(work_root: Path, task_id: str) -> tuple[list[tuple[str, bytes]], dict[str, Any]]:
    task_root = work_root.resolve() / "remote-tasks" / task_id
    task_file = work_root.resolve() / "agent-inbox" / f"{task_id}.json"
    state_file = work_root.resolve() / "agent-state" / f"{task_id}.json"
    if not task_file.is_file() or not state_file.is_file():
        raise TransportError("Task inbox or persisted worker state is missing")
    state = json.loads(state_file.read_text(encoding="utf-8"))
    if not isinstance(state, dict) or state.get("task_id") != task_id or state.get("status") != "completed":
        raise TransportError("Only a locally completed task can be submitted")
    task = json.loads(task_file.read_text(encoding="utf-8"))
    manifest = json.loads((task_root / "input/manifest.json").read_text(encoding="utf-8"))
    source_receipt = json.loads((task_root / "input/provenance-receipt.json").read_text(encoding="utf-8"))
    if not isinstance(source_receipt, dict):
        raise TransportError("Fetched source provenance receipt is not a JSON object")
    canonical_source_receipt = dict(source_receipt)
    recorded_source_receipt_sha = canonical_source_receipt.pop("receipt_sha256", None)
    actual_source_receipt_sha = hashlib.sha256(json.dumps(
        canonical_source_receipt, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")).hexdigest()
    if (recorded_source_receipt_sha != manifest.get("provenance_receipt_sha256")
            or recorded_source_receipt_sha != actual_source_receipt_sha):
        raise TransportError("Canonical source provenance receipt does not match the fetched task manifest or its hash")
    origin_path = task_root / "transport-origin.json"
    if not origin_path.is_file():
        raise TransportError("Verified task-origin receipt is missing")
    origin = json.loads(origin_path.read_text(encoding="utf-8"))
    if origin.get("task_id") != task_id or not re.fullmatch(r"sha256:[0-9a-f]{64}", str(origin.get("artifact_digest", ""))):
        raise TransportError("Verified task-origin receipt is invalid")
    candidate_dir = task_root / "candidates"
    if not candidate_dir.is_dir():
        raise TransportError("Candidate output directory is missing")
    files: list[tuple[str, bytes]] = []
    output_inventory = []
    expected_outputs = set()
    for page in task.get("pages", []):
        page_path = task_root / "input/page-text" / f"page-{page:02d}.txt"
        if page_path.is_file() and page_path.read_text(encoding="utf-8").strip():
            expected_outputs.add(f"page-{page:02d}.candidates.json")
    for path in sorted(candidate_dir.iterdir()):
        if path.is_symlink() or not path.is_file() or not PAGE_FILE_RE.fullmatch(path.name):
            raise TransportError("Candidate output directory contains an unsupported entry")
        raw = path.read_bytes()
        if len(raw) > MAX_RESULT_FILE_BYTES:
            raise TransportError("Candidate result exceeds the per-file size limit")
        try:
            candidate = json.loads(raw.decode("utf-8"))
        except (UnicodeError, json.JSONDecodeError) as exc:
            raise TransportError(f"Candidate result is invalid JSON: {path.name}") from exc
        if not isinstance(candidate, dict):
            raise TransportError(f"Candidate result must be a JSON object: {path.name}")
        safety = candidate.get("safety", {})
        source = candidate.get("source", {})
        if not isinstance(safety, dict) or not isinstance(source, dict):
            raise TransportError(f"Candidate result safety/source sections are invalid: {path.name}")
        page_match = re.fullmatch(r"page-(\d{2,3})\.candidates\.json", path.name)
        page_number = int(page_match.group(1)) if page_match else None
        source_page = task_root / "input/page-text" / f"page-{page_number:02d}.txt" if page_number else None
        expected_input_hash = hashlib.sha256(source_page.read_bytes()).hexdigest() if source_page and source_page.is_file() else None
        if (candidate.get("kind") != "dkb_ollama_semantic_candidates"
                or source.get("page") != page_number or candidate.get("input_text_sha256") != expected_input_hash
                or safety.get("candidate_only") is not True
                or safety.get("master_data_mutated") is not False
                or source.get("source_code") != manifest.get("source_code")
                or source.get("source_sha256") != manifest.get("source_sha256")):
            raise TransportError(f"Candidate output failed the review-only/source identity contract: {path.name}")
        files.append((f"candidates/{path.name}", raw))
        output_inventory.append({"path": path.name, "size_bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()})
    if {path.name for path in candidate_dir.iterdir()} != expected_outputs:
        raise TransportError("Candidate output inventory does not exactly match the completed non-empty task pages")
    if not files:
        raise TransportError("No candidate outputs are available for submission")
    actual_candidate_count = sum(
        len(json.loads(data.decode("utf-8")).get("candidates", []))
        for path, data in files if path.startswith("candidates/")
    )
    if type(state.get("candidate_count")) is not int or state["candidate_count"] != actual_candidate_count:
        raise TransportError("Persisted worker candidate count does not match the submitted candidate files")
    receipt = {
        "schema_version": 1,
        "kind": "dkb_ae_local_candidate_transport_receipt",
        "repository": REPOSITORY,
        "task_id": task_id,
        "origin_run_id": origin.get("origin_run_id"),
        "origin_run_sha": origin.get("origin_run_sha"),
        "origin_artifact_id": origin.get("artifact_id"),
        "origin_artifact_digest": origin.get("artifact_digest"),
        "source_code": manifest.get("source_code"),
        "source_sha256": manifest.get("source_sha256"),
        "source_path": source_receipt.get("source_path"),
        "document_date": source_receipt.get("document_date"),
        "market": source_receipt.get("market"),
        "page_count": source_receipt.get("page_count"),
        "source_provenance_receipt_path": manifest.get("provenance_receipt_path"),
        "source_provenance_receipt_sha256": source_receipt.get("receipt_sha256"),
        "source_origin_artifact_id": source_receipt.get("origin_artifact_id"),
        "source_origin_artifact_digest": source_receipt.get("origin_artifact_digest"),
        "source_page_text_files": source_receipt.get("page_text_files"),
        "processed_pages": task.get("pages", []),
        "candidate_files": output_inventory,
        "candidate_count": state.get("candidate_count"),
        "worker_status": "completed",
        "master_data_mutated": False,
        "import_specs_created": False,
        "review_required": True,
    }
    canonical = json.dumps(receipt, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    receipt["receipt_sha256"] = hashlib.sha256(canonical).hexdigest()
    receipt_bytes = (json.dumps(receipt, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")
    files.append(("transport-receipt.json", receipt_bytes))
    return files, receipt


def dispatch_trusted_intake(token: str, task_id: str, pr_number: int,
                            head_sha: str) -> dict[str, str]:
    """Wake trusted-main intake after publishing a result PR; polling remains a fallback."""
    if (not TASK_ID_RE.fullmatch(task_id) or type(pr_number) is not int or pr_number < 1
            or not re.fullmatch(r"[0-9a-f]{40}", str(head_sha))):
        return {"status": "failed", "error": "Result PR identity is invalid"}
    try:
        _request(
            f"/repos/{REPOSITORY}/dispatches",
            token,
            method="POST",
            payload={
                "event_type": "dkb_ae_result_pr_submitted",
                "client_payload": {
                    "task_id": task_id,
                    "pull_request_number": pr_number,
                    "head_sha": head_sha,
                },
            },
        )
    except TransportError as exc:
        # The result PR is already safely published. Do not report submission failure:
        # the hourly trusted-main scan remains a recovery path if dispatch is unavailable.
        return {"status": "failed", "error": str(exc)}
    return {"status": "dispatched"}


def submit_results(token: str, task_id: str, work_root: Path) -> dict[str, Any]:
    if not TASK_ID_RE.fullmatch(task_id):
        raise TransportError("task_id is not a safe identifier")
    files, receipt = _candidate_payloads(work_root, task_id)
    main_ref = _json_request(f"/repos/{REPOSITORY}/git/ref/heads/main", token)
    main_sha = main_ref.get("object", {}).get("sha")
    if not isinstance(main_sha, str) or not re.fullmatch(r"[0-9a-f]{40}", main_sha):
        raise TransportError("Could not resolve the current main commit")
    branch = f"ae-local-results/{task_id}"
    try:
        _json_request(f"/repos/{REPOSITORY}/git/ref/heads/{branch}", token)
    except TransportError as exc:
        if "HTTP 404" not in str(exc):
            raise
    else:
        raise TransportError("A result branch already exists for this task; refusing duplicate publication")
    blobs = []
    for path, data in files:
        if path.startswith("/") or ".." in PurePosixPath(path).parts:
            raise TransportError("Result path is not allowlisted")
        blob = _json_request(f"/repos/{REPOSITORY}/git/blobs", token, method="POST", payload={
            "content": base64.b64encode(data).decode("ascii"),
            "encoding": "base64",
        })
        sha = blob.get("sha")
        if not isinstance(sha, str) or not re.fullmatch(r"[0-9a-f]{40}", sha):
            raise TransportError("GitHub did not return a valid result blob SHA")
        blobs.append({"path": f"data/source_intake/ae_local_results/{task_id}/{path}", "mode": "100644", "type": "blob", "sha": sha})
    tree = _json_request(f"/repos/{REPOSITORY}/git/trees", token, method="POST", payload={
        "base_tree": main_sha, "tree": blobs,
    })
    tree_sha = tree.get("sha")
    if not isinstance(tree_sha, str):
        raise TransportError("GitHub did not return a result tree SHA")
    commit = _json_request(f"/repos/{REPOSITORY}/git/commits", token, method="POST", payload={
        "message": f"AE local candidate results: {task_id}",
        "tree": tree_sha,
        "parents": [main_sha],
    })
    commit_sha = commit.get("sha")
    if not isinstance(commit_sha, str):
        raise TransportError("GitHub did not return a result commit SHA")
    _json_request(f"/repos/{REPOSITORY}/git/refs", token, method="POST", payload={
        "ref": f"refs/heads/{branch}", "sha": commit_sha,
    })
    pr = _json_request(f"/repos/{REPOSITORY}/pulls", token, method="POST", payload={
        "title": f"AE local candidate results: {task_id}",
        "head": branch,
        "base": "main",
        "body": (
            "## Local AE worker result handoff\n\n"
            f"- Task: `{task_id}`\n"
            f"- Candidate files: {len(receipt['candidate_files'])}\n"
            f"- Candidate count: {receipt['candidate_count']}\n"
            "- Review-only: true\n"
            "- Master data changed: false\n"
            "- Import specifications created: false\n\n"
            "This PR contains candidate outputs and a transport receipt only. "
            "Trusted AE must independently validate provenance and run canonical triage. "
            "No importer or master-data write is authorized by this PR."
        ),
    })
    intake_dispatch = dispatch_trusted_intake(token, task_id, pr.get("number"), commit_sha)
    result = {"pull_request_number": pr.get("number"), "pull_request_url": pr.get("html_url"),
              "branch": branch, "head_sha": commit_sha, "candidate_files": len(receipt["candidate_files"]),
              "candidate_count": receipt["candidate_count"], "master_data_mutated": False,
              "intake_dispatch": intake_dispatch["status"]}
    if "error" in intake_dispatch:
        result["intake_dispatch_error"] = intake_dispatch["error"]
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("list", "fetch", "submit"))
    parser.add_argument("--task-id")
    parser.add_argument("--work-root", type=Path, default=Path.cwd())
    args = parser.parse_args(argv)
    try:
        token = get_access_token(DpapiTokenStore())
        if args.command == "list":
            print(json.dumps(list_available_tasks(token), ensure_ascii=False, indent=2))
        elif args.command == "fetch":
            if not args.task_id:
                parser.error("--task-id is required for fetch")
            print(json.dumps(fetch_task(token, args.task_id, args.work_root), ensure_ascii=False, indent=2))
        else:
            if not args.task_id:
                parser.error("--task-id is required for submit")
            print(json.dumps(submit_results(token, args.task_id, args.work_root), ensure_ascii=False, indent=2))
    except (DeviceAuthError, TransportError, OSError, ValueError) as exc:
        print(f"Transport error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
