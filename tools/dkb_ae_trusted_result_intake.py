#!/usr/bin/env python3
"""Independently verify AE local-worker result PRs and run trusted canonical triage.

This tool runs only from trusted main. It reads PR data through GitHub's API,
never checks out or executes PR-controlled code, and emits review-only reports.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import io
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path, PurePosixPath
from typing import Any

try:
    from tools.dkb_ae_artifact_provenance import (
        validate_receipt_against_source_registry,
        validate_receipt_page_text,
        validate_receipt_payload,
        validate_receipt_source_identity,
    )
    from tools.dkb_ollama_candidate_canonical_triage import build_report
except ModuleNotFoundError:
    from dkb_ae_artifact_provenance import (
        validate_receipt_page_text,
        validate_receipt_payload,
        validate_receipt_source_identity,
    )
    from dkb_ollama_candidate_canonical_triage import build_report

API = "https://api.github.com"
REPO = "xbodzio7/Dacia-Knowledge-Base"
TASK_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{2,79}$")
PAGE_RE = re.compile(r"^page-(\d{2,3})\.candidates\.json$")
SHA_RE = re.compile(r"^[0-9a-f]{40}$")
DIGEST_RE = re.compile(r"^sha256:[0-9a-f]{64}$")
RESULT_ROOT = "data/source_intake/ae_local_results/"
MAX_ARCHIVE = 500 * 1024 * 1024
MAX_UNPACKED = 500 * 1024 * 1024
MAX_FILES = 2000
MAX_CANDIDATE = 10 * 1024 * 1024


class IntakeError(RuntimeError):
    """Raised when a result PR or its provenance cannot be trusted."""


def request(path: str, token: str, *, raw: bool = False) -> bytes:
    if not path.startswith("/") or path.startswith("//") or ".." in PurePosixPath(path).parts:
        raise IntakeError("GitHub API path is unsafe")
    req = urllib.request.Request(
        API + path,
        headers={
            "Accept": "application/vnd.github+json" if not raw else "application/vnd.github+json",
            "Authorization": f"Bearer {token}",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "DKB-AE-trusted-result-intake",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=90) as response:
            data = response.read(MAX_ARCHIVE + 1)
    except urllib.error.HTTPError as exc:
        detail = exc.read(2000).decode("utf-8", errors="replace")
        raise IntakeError(f"GitHub API HTTP {exc.code}: {detail}") from exc
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise IntakeError(f"GitHub API request failed: {exc}") from exc
    if len(data) > MAX_ARCHIVE:
        raise IntakeError("GitHub response exceeds the bounded size limit")
    return data


def api_json(path: str, token: str) -> Any:
    try:
        return json.loads(request(path, token).decode("utf-8"))
    except (UnicodeError, json.JSONDecodeError) as exc:
        raise IntakeError("GitHub API returned invalid JSON") from exc


def b64_json(value: dict[str, Any], label: str) -> dict[str, Any]:
    if not isinstance(value, dict) or value.get("encoding") != "base64" or not isinstance(value.get("content"), str):
        raise IntakeError(f"{label} is not available as a base64 GitHub blob")
    try:
        decoded = base64.b64decode(re.sub(r"\s+", "", value["content"]), validate=True)
        result = json.loads(decoded.decode("utf-8"))
    except (ValueError, UnicodeError, json.JSONDecodeError) as exc:
        raise IntakeError(f"{label} is not valid UTF-8 JSON") from exc
    if not isinstance(result, dict):
        raise IntakeError(f"{label} must be a JSON object")
    return result


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def safe_zip(data: bytes) -> dict[str, bytes]:
    if len(data) > MAX_ARCHIVE:
        raise IntakeError("Artifact archive exceeds the size limit")
    try:
        archive = zipfile.ZipFile(io.BytesIO(data))
    except zipfile.BadZipFile as exc:
        raise IntakeError("Artifact is not a valid ZIP archive") from exc
    result: dict[str, bytes] = {}
    seen: set[str] = set()
    total = 0
    with archive:
        entries = archive.infolist()
        if not entries or len(entries) > MAX_FILES:
            raise IntakeError("Artifact has an invalid member count")
        for entry in entries:
            name = entry.filename
            parts = name.rstrip("/").split("/")
            mode = (entry.external_attr >> 16) & 0xFFFF
            if (not name or name.startswith("/") or "\\" in name or "\x00" in name
                    or re.match(r"^[A-Za-z]:", name)
                    or any(p in {"", ".", ".."} or p.endswith((".", " ")) or ":" in p for p in parts)
                    or PurePosixPath(name).is_absolute() or name in seen
                    or (mode & 0o170000) == 0o120000):
                raise IntakeError("Artifact contains an unsafe, duplicate or symbolic-link path")
            seen.add(name)
            if entry.is_dir():
                continue
            total += entry.file_size
            if entry.file_size < 0 or total > MAX_UNPACKED:
                raise IntakeError("Artifact exceeds the unpacked size limit")
            raw = archive.read(entry)
            if len(raw) != entry.file_size:
                raise IntakeError("Artifact member size is inconsistent")
            result[name] = raw
    return result


def artifact_for_run(run_id: int, artifact_id: int, expected_name: str,
                     expected_digest: str, token: str) -> tuple[dict[str, Any], bytes]:
    if type(run_id) is not int or run_id < 1 or type(artifact_id) is not int or artifact_id < 1:
        raise IntakeError("Artifact or workflow-run ID is invalid")
    if not DIGEST_RE.fullmatch(str(expected_digest)):
        raise IntakeError("Expected artifact digest is malformed")
    run = api_json(f"/repos/{REPO}/actions/runs/{run_id}", token)
    if (run.get("id") != run_id or run.get("status") != "completed"
            or run.get("conclusion") != "success" or run.get("head_branch") != "main"
            or not SHA_RE.fullmatch(str(run.get("head_sha", "")))):
        raise IntakeError("Origin workflow run is not a successful run on main")
    listing = api_json(f"/repos/{REPO}/actions/runs/{run_id}/artifacts?per_page=100", token)
    matches = [a for a in listing.get("artifacts", [])
               if a.get("id") == artifact_id and a.get("name") == expected_name]
    if len(matches) != 1:
        raise IntakeError("Expected artifact is not uniquely attached to the origin workflow run")
    artifact = matches[0]
    if artifact.get("expired") is not False or artifact.get("digest") != expected_digest:
        raise IntakeError("Origin artifact is expired or its GitHub digest differs")
    archive = request(f"/repos/{REPO}/actions/artifacts/{artifact_id}/zip", token)
    if type(artifact.get("size_in_bytes")) is int and len(archive) != artifact["size_in_bytes"]:
        raise IntakeError("Downloaded artifact size differs from GitHub artifact metadata")
    if sha256(archive) != expected_digest.removeprefix("sha256:"):
        raise IntakeError("Downloaded origin ZIP does not match GitHub's artifact digest")
    return {"run": run, "artifact": artifact}, archive


def canonical_receipt(path: str, expected_sha: str, token: str, root: Path) -> dict[str, Any]:
    prefix = "data/source_intake/verified_input_bundle_receipts/"
    if (not isinstance(path, str) or not path.startswith(prefix) or "\\" in path
            or any(p in {"", ".", ".."} for p in path.split("/"))):
        raise IntakeError("Source provenance receipt path is not canonical")
    encoded = api_json(
        f"/repos/{REPO}/contents/{urllib.parse.quote(path, safe='/')}?ref=main", token
    )
    receipt = b64_json(encoded, "Canonical source receipt")
    validate_receipt_payload(receipt)
    validate_receipt_against_source_registry(root, receipt)
    if receipt.get("receipt_sha256") != expected_sha:
        raise IntakeError("Canonical source receipt hash differs from result receipt")
    return receipt


def verify_source_archive(receipt: dict[str, Any], token: str) -> dict[str, bytes]:
    run_id = receipt["origin_workflow_run_id"]
    artifact_id = receipt["origin_artifact_id"]
    _, archive = artifact_for_run(
        run_id, artifact_id, receipt["origin_artifact_name"],
        receipt["origin_artifact_digest"], token,
    )
    members = safe_zip(archive)
    expected = {p["file"] for p in receipt["page_text_files"]}
    discovered: dict[str, bytes] = {}
    for name, data in members.items():
        path = PurePosixPath(name)
        if path.parent.name == "page-text" and path.name.endswith(".txt"):
            if path.name in discovered:
                raise IntakeError("Original source artifact contains duplicate page-text basenames")
            discovered[path.name] = data
    if set(discovered) != expected:
        raise IntakeError("Original source artifact page-text inventory differs from canonical receipt")
    if len(archive) != receipt["origin_archive_size_bytes"]:
        raise IntakeError("Original source artifact size differs from canonical receipt")
    for item in receipt["page_text_files"]:
        validate_receipt_page_text(
            receipt, page_number=int(re.search(r"\d+", item["file"]).group()),
            page_text=discovered[item["file"]],
        )
    return {f"page-text/{name}": data for name, data in discovered.items()}


def verify_task_archive(task_id: str, result: dict[str, Any], source_receipt: dict[str, Any],
                        source_pages: dict[str, bytes], token: str) -> tuple[dict[str, Any], dict[str, Any], dict[str, bytes]]:
    task_name = f"DKB_AE_Local_Task_{task_id}"
    origin, archive = artifact_for_run(
        result["origin_run_id"], result["origin_artifact_id"], task_name,
        result["origin_artifact_digest"], token,
    )
    if (origin["run"]["head_sha"] != result.get("origin_run_sha")
            or origin["artifact"]["id"] != result.get("origin_artifact_id")
            or origin["artifact"]["digest"] != result.get("origin_artifact_digest")):
        raise IntakeError("Result receipt task artifact provenance differs from GitHub's independently verified metadata")
    members = safe_zip(archive)
    required = {"task.json", "input/manifest.json", "input/provenance-receipt.json"}
    if not required.issubset(members):
        raise IntakeError("Trusted task artifact is missing required contract files")
    task = json.loads(members["task.json"].decode("utf-8"))
    manifest = json.loads(members["input/manifest.json"].decode("utf-8"))
    bundled_receipt = json.loads(members["input/provenance-receipt.json"].decode("utf-8"))
    if (task.get("kind") != "dkb_local_ollama_task" or task.get("task_id") != task_id
            or task.get("schema_version") != 1):
        raise IntakeError("Trusted task identity or schema is invalid")
    validate_receipt_payload(bundled_receipt)
    if bundled_receipt.get("receipt_sha256") != source_receipt.get("receipt_sha256"):
        raise IntakeError("Task artifact does not bind to the canonical source receipt")
    if manifest.get("kind") != "dkb_existing_page_text_input_bundle" or manifest.get("pdf_reextracted") is not False or manifest.get("extraction_reused") is not True:
        raise IntakeError("Task manifest does not satisfy the retained-page-text contract")
    expected_manifest_pages = sorted(entry["file"] for entry in source_receipt["page_text_files"])
    if manifest.get("pages") != expected_manifest_pages:
        raise IntakeError("Task manifest page inventory differs from the canonical source receipt")
    validate_receipt_source_identity(
        source_receipt, source_code=manifest.get("source_code"),
        source_sha256=manifest.get("source_sha256"), source_path=manifest.get("source_path"),
        document_date=manifest.get("document_date"), market=manifest.get("market"),
        page_count=manifest.get("page_count"), origin_artifact_id=manifest.get("origin_artifact_id"),
        artifact_sha256=manifest.get("artifact_sha256"),
        receipt_sha256=manifest.get("provenance_receipt_sha256"),
    )
    pages = {}
    for entry in source_receipt["page_text_files"]:
        name = f"input/page-text/{entry['file']}"
        if name not in members:
            raise IntakeError(f"Trusted task artifact is missing {name}")
        validate_receipt_page_text(
            source_receipt, page_number=int(re.search(r"\d+", entry["file"]).group()),
            page_text=members[name],
        )
        if members[name] != source_pages[f"page-text/{entry['file']}"]:
            raise IntakeError("Task artifact page text differs from independently fetched original source artifact")
        pages[entry["file"]] = members[name]
    allowed = required | {f"input/page-text/{name}" for name in pages}
    if set(members) != allowed:
        raise IntakeError("Trusted task artifact contains unexpected members")
    requested = task.get("pages")
    if (not isinstance(requested, list) or not requested
            or any(type(p) is not int or p < 1 or p > source_receipt["page_count"] for p in requested)
            or len(set(requested)) != len(requested)):
        raise IntakeError("Trusted task page allowlist is invalid")
    return task, manifest, pages


def verify_result_receipt(receipt: dict[str, Any], task_id: str,
                          task: dict[str, Any], manifest: dict[str, Any],
                          files: dict[str, bytes], page_text: dict[str, bytes],
                          source_receipt: dict[str, Any]) -> list[tuple[int, dict[str, Any]]]:
    if (receipt.get("schema_version") != 1
            or receipt.get("kind") != "dkb_ae_local_candidate_transport_receipt"
            or receipt.get("repository") != REPO or receipt.get("task_id") != task_id):
        raise IntakeError("Candidate transport receipt identity or schema is invalid")
    canonical = dict(receipt)
    recorded = canonical.pop("receipt_sha256", None)
    actual = sha256(json.dumps(canonical, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8"))
    if recorded != actual:
        raise IntakeError("Candidate transport receipt SHA-256 integrity check failed")
    if (receipt.get("worker_status") != "completed" or receipt.get("master_data_mutated") is not False
            or receipt.get("import_specs_created") is not False or receipt.get("review_required") is not True):
        raise IntakeError("Worker result is not explicitly review-only")
    for field, expected in {
        "origin_run_id": receipt.get("origin_run_id"),
        "origin_artifact_id": receipt.get("origin_artifact_id"),
        "origin_artifact_digest": receipt.get("origin_artifact_digest"),
        "source_code": manifest["source_code"], "source_sha256": manifest["source_sha256"],
        "source_path": manifest["source_path"], "document_date": manifest["document_date"],
        "market": manifest["market"], "page_count": manifest["page_count"],
        "source_provenance_receipt_sha256": manifest["provenance_receipt_sha256"],
        "source_page_text_files": source_receipt["page_text_files"],
        "processed_pages": task["pages"],
    }.items():
        if receipt.get(field) != expected:
            raise IntakeError(f"Candidate result receipt field {field} does not match trusted task")
    if (receipt.get("source_origin_artifact_id") != manifest["origin_artifact_id"]
            or receipt.get("source_origin_artifact_digest") != f"sha256:{manifest['artifact_sha256']}"):
        raise IntakeError("Candidate result receipt source artifact identity differs")
    inventory = receipt.get("candidate_files")
    if not isinstance(inventory, list) or not inventory:
        raise IntakeError("Candidate result file inventory is empty or invalid")
    if len({item.get("path") for item in inventory if isinstance(item, dict)}) != len(inventory):
        raise IntakeError("Candidate result inventory has duplicate paths")
    expected_names = set()
    parsed = []
    for item in inventory:
        if not isinstance(item, dict):
            raise IntakeError("Candidate result inventory entry is invalid")
        name = item.get("path")
        match = PAGE_RE.fullmatch(str(name))
        if not match:
            raise IntakeError("Candidate result filename is not allowlisted")
        page = int(match.group(1))
        if page not in task["pages"] or page in [p for p, _ in parsed]:
            raise IntakeError("Candidate result page is outside task allowlist or duplicated")
        raw = files.get(f"candidates/{name}")
        if raw is None or len(raw) != item.get("size_bytes") or sha256(raw) != item.get("sha256"):
            raise IntakeError("Candidate file size or SHA-256 differs from transport receipt")
        if len(raw) > MAX_CANDIDATE:
            raise IntakeError("Candidate file exceeds the per-file size limit")
        candidate = json.loads(raw.decode("utf-8"))
        source_text = page_text[f"page-{page:02d}.txt"]
        candidate_source = candidate.get("source") if isinstance(candidate, dict) else None
        candidate_safety = candidate.get("safety") if isinstance(candidate, dict) else None
        if (not isinstance(candidate, dict) or not isinstance(candidate_source, dict)
                or not isinstance(candidate_safety, dict)
                or candidate.get("kind") != "dkb_ollama_semantic_candidates"
                or candidate_source.get("source_code") != manifest["source_code"]
                or candidate_source.get("source_sha256") != manifest["source_sha256"]
                or candidate_source.get("page") != page
                or candidate.get("input_text_sha256") != sha256(source_text)
                or candidate_safety.get("candidate_only") is not True
                or candidate_safety.get("master_data_mutated") is not False):
            raise IntakeError("Candidate file does not match trusted source page or review-only contract")
        parsed.append((page, candidate))
        expected_names.add(f"candidates/{name}")
    if expected_names != {name for name in files if name.startswith("candidates/")}:
        raise IntakeError("Candidate result PR contains unexpected or unlisted candidate files")
    expected_pages = {
        page for page in task["pages"] if page_text[f"page-{page:02d}.txt"].decode("utf-8").strip()
    }
    if {page for page, _ in parsed} != expected_pages:
        raise IntakeError("Candidate result page inventory does not match completed non-empty task pages")
    count = sum(len(candidate.get("candidates", [])) for _, candidate in parsed)
    if type(receipt.get("candidate_count")) is not int or receipt["candidate_count"] != count:
        raise IntakeError("Candidate count differs from verified candidate payloads")
    return parsed


def read_blob(sha: str, token: str) -> bytes:
    if not SHA_RE.fullmatch(sha):
        raise IntakeError("Git blob SHA is malformed")
    value = api_json(f"/repos/{REPO}/git/blobs/{sha}", token)
    if value.get("encoding") != "base64" or not isinstance(value.get("content"), str):
        raise IntakeError("GitHub candidate blob is not base64 encoded")
    try:
        return base64.b64decode(re.sub(r"\s+", "", value["content"]), validate=True)
    except ValueError as exc:
        raise IntakeError("GitHub candidate blob has invalid base64") from exc


def inspect_pr(pr: dict[str, Any], token: str, root: Path, output: Path) -> dict[str, Any]:
    number = pr.get("number")
    head = pr.get("head", {})
    base = pr.get("base", {})
    branch = head.get("ref", "")
    match = re.fullmatch(r"ae-local-results/([a-z0-9][a-z0-9_-]{2,79})", branch)
    if not match or pr.get("state") != "open" or pr.get("draft") is True:
        raise IntakeError("PR is not an open, non-draft AE result PR")
    task_id = match.group(1)
    if (head.get("repo", {}).get("full_name") != REPO or base.get("ref") != "main"
            or base.get("repo", {}).get("full_name") != REPO):
        raise IntakeError("Result PR head or base repository is not canonical")
    pr_detail = api_json(f"/repos/{REPO}/pulls/{number}", token)
    head_sha = pr_detail.get("head", {}).get("sha")
    base_sha = pr_detail.get("base", {}).get("sha")
    if not SHA_RE.fullmatch(str(head_sha)) or not SHA_RE.fullmatch(str(base_sha)):
        raise IntakeError("Result PR head or base SHA is invalid")
    commits = api_json(f"/repos/{REPO}/pulls/{number}/commits?per_page=100", token)
    if not isinstance(commits, list) or len(commits) != 1 or commits[0].get("sha") != head_sha:
        raise IntakeError("Result PR must contain exactly its declared single head commit")
    commit = commits[0].get("commit", {})
    parents = commit.get("parents", [])
    if len(parents) != 1 or not SHA_RE.fullmatch(str(parents[0].get("sha", ""))):
        raise IntakeError("Result PR commit must have exactly one valid parent")
    main_ref = api_json(f"/repos/{REPO}/git/ref/heads/main", token)
    current_main_sha = main_ref.get("object", {}).get("sha")
    if base_sha != current_main_sha:
        raise IntakeError("Result PR base changed during intake; retry against the current main snapshot")
    compare = api_json(f"/repos/{REPO}/compare/{parents[0]['sha']}...{current_main_sha}", token)
    if compare.get("status") not in {"ahead", "identical"}:
        raise IntakeError("Result PR commit parent is not an ancestor of current main")
    files_response = api_json(f"/repos/{REPO}/pulls/{number}/files?per_page=100", token)
    if not isinstance(files_response, list):
        raise IntakeError("GitHub returned an invalid result PR file list")
    prefix = f"{RESULT_ROOT}{task_id}/"
    paths = [item.get("filename") for item in files_response]
    if len(paths) != len(set(paths)) or any(not isinstance(p, str) or not p.startswith(prefix) for p in paths):
        raise IntakeError("Result PR contains duplicate or out-of-scope file paths")
    by_path = {item["filename"]: item for item in files_response}
    receipt_path = prefix + "transport-receipt.json"
    if receipt_path not in by_path:
        raise IntakeError("Result PR is missing its transport receipt")
    receipt_raw = read_blob(by_path[receipt_path].get("sha", ""), token)
    try:
        receipt = json.loads(receipt_raw.decode("utf-8"))
    except (UnicodeError, json.JSONDecodeError) as exc:
        raise IntakeError("Result transport receipt is invalid JSON") from exc
    if not isinstance(receipt, dict):
        raise IntakeError("Result transport receipt must be an object")
    source = canonical_receipt(receipt.get("source_provenance_receipt_path"),
                               receipt.get("source_provenance_receipt_sha256"), token, root)
    validate_receipt_source_identity(
        source, source_code=receipt.get("source_code"), source_sha256=receipt.get("source_sha256"),
        source_path=receipt.get("source_path"), document_date=receipt.get("document_date"),
        market=receipt.get("market"), page_count=receipt.get("page_count"),
        origin_artifact_id=receipt.get("source_origin_artifact_id"),
        artifact_sha256=receipt.get("source_origin_artifact_digest"),
        receipt_sha256=receipt.get("source_provenance_receipt_sha256"),
    )
    source_pages = verify_source_archive(source, token)
    task, manifest, task_pages = verify_task_archive(task_id, receipt, source, source_pages, token)
    inventory = receipt.get("candidate_files")
    if not isinstance(inventory, list) or not inventory:
        raise IntakeError("Result receipt candidate inventory is missing or invalid")
    if any(not isinstance(item, dict) or not PAGE_RE.fullmatch(str(item.get("path", ""))) for item in inventory):
        raise IntakeError("Result receipt contains a candidate path outside the strict page-file allowlist")
    candidate_paths = {prefix + "candidates/" + item["path"] for item in inventory}
    expected_paths = candidate_paths | {receipt_path}
    if set(paths) != expected_paths:
        raise IntakeError("Result PR file set does not exactly match receipt candidate inventory")
    candidate_bytes = {}
    for item in files_response:
        path = item["filename"]
        if path == receipt_path:
            continue
        relative = path[len(prefix):]
        if not relative.startswith("candidates/"):
            raise IntakeError("Result PR includes a non-candidate payload")
        candidate_bytes[relative] = read_blob(item.get("sha", ""), token)
    parsed = verify_result_receipt(receipt, task_id, task, manifest, candidate_bytes, task_pages, source)
    for page, candidate in parsed:
        page_name = f"page-{page:02d}.txt"
        report = build_report(
            candidate, manifest, task_pages[page_name].decode("utf-8"),
            root / "data/master", source,
        )
        target = output / f"pr-{number}" / f"page-{page:02d}.triage.json"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    summary = {
        "pull_request": number, "task_id": task_id, "head_sha": head_sha,
        "source_code": manifest["source_code"], "candidate_pages": len(parsed),
        "candidate_count": receipt["candidate_count"], "reports": len(parsed),
        "review_only": True, "import_specs_created": False, "master_data_mutated": False,
    }
    target = output / f"pr-{number}" / "intake-summary.json"
    target.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--repo-root", type=Path, default=Path.cwd())
    args = parser.parse_args()
    token = os.environ.get("GITHUB_TOKEN", "")
    if not token:
        print("ERROR: GITHUB_TOKEN is required", file=sys.stderr)
        return 2
    try:
        listing = api_json(f"/repos/{REPO}/pulls?state=open&base=main&per_page=100", token)
        if not isinstance(listing, list):
            raise IntakeError("GitHub open-PR listing is invalid")
        results = []
        failures = []
        for pr in listing:
            branch = pr.get("head", {}).get("ref", "")
            if not branch.startswith("ae-local-results/"):
                continue
            try:
                results.append(inspect_pr(pr, token, args.repo_root.resolve(), args.output.resolve()))
            except (IntakeError, OSError, ValueError, KeyError, TypeError) as exc:
                failures.append({"pull_request": pr.get("number"), "error": str(exc)})
        args.output.mkdir(parents=True, exist_ok=True)
        summary = {"kind": "dkb_ae_trusted_result_intake", "verified": results,
                   "rejected": failures, "review_only": True,
                   "import_specs_created": False, "master_data_mutated": False}
        (args.output / "intake-summary.json").write_text(
            json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        print(json.dumps({"status": "completed", "verified_prs": len(results),
                          "rejected_prs": len(failures), "master_data_mutated": False}))
        return 0
    except (IntakeError, OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
