#!/usr/bin/env python3
"""Publish one explicitly registered, provenance-verified local AE worker task."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
import zipfile
import io
from pathlib import Path, PurePosixPath
from typing import Any

try:
    from tools.dkb_ae_artifact_provenance import (
        load_verified_source_text_receipt,
        validate_receipt_source_identity,
        validate_receipt_page_text,
        validate_receipt_payload,
    )
except ModuleNotFoundError:
    from dkb_ae_artifact_provenance import (
        load_verified_source_text_receipt,
        validate_receipt_source_identity,
        validate_receipt_page_text,
        validate_receipt_payload,
    )

API_ROOT = "https://api.github.com"
REPOSITORY = "xbodzio7/Dacia-Knowledge-Base"
REGISTRY_PATH = "data/source_intake/dkb_ae_local_task_registry.json"
ARTIFACT_PREFIX = "DKB_AE_Local_Task_"
TASK_ID_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{2,79}$")
PAGE_RE = re.compile(r"^page-(\d{2,3})\.txt$")
MAX_ARCHIVE_BYTES = 500 * 1024 * 1024
MAX_FILES = 2000
MAX_UNPACKED_BYTES = 500 * 1024 * 1024
MAX_PAGE_BYTES = 10 * 1024 * 1024


class ProducerError(RuntimeError):
    """Raised when a registered task cannot be published safely."""


def _request(path: str, token: str, *, accept: str = "application/vnd.github+json") -> bytes:
    if not path.startswith("/") or path.startswith("//") or ".." in PurePosixPath(path).parts:
        raise ProducerError("GitHub API path is not safe")
    request = urllib.request.Request(
        API_ROOT + path,
        headers={
            "Accept": accept,
            "Authorization": f"Bearer {token}",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "DKB-AE-trusted-task-producer",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            payload = response.read(MAX_ARCHIVE_BYTES + 1)
    except urllib.error.HTTPError as exc:
        detail = exc.read(2000).decode("utf-8", errors="replace")
        raise ProducerError(f"GitHub API returned HTTP {exc.code}: {detail}") from exc
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise ProducerError(f"GitHub API request failed: {exc}") from exc
    if len(payload) > MAX_ARCHIVE_BYTES:
        raise ProducerError("GitHub response exceeds the producer size limit")
    return payload


def _json_request(path: str, token: str) -> dict[str, Any]:
    try:
        value = json.loads(_request(path, token).decode("utf-8"))
    except (UnicodeError, json.JSONDecodeError) as exc:
        raise ProducerError("GitHub API returned invalid JSON") from exc
    if not isinstance(value, dict):
        raise ProducerError("GitHub API response must be a JSON object")
    return value


def load_task_registry(root: Path) -> list[dict[str, Any]]:
    path = root / REGISTRY_PATH
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ProducerError(f"Cannot read canonical local-task registry: {exc}") from exc
    if not isinstance(payload, dict) or payload.get("schema_version") != 1 or payload.get("kind") != "dkb_ae_local_task_registry":
        raise ProducerError("Unsupported local-task registry schema")
    tasks = payload.get("tasks")
    if not isinstance(tasks, list):
        raise ProducerError("Local-task registry tasks must be a list")
    seen: set[str] = set()
    for task in tasks:
        if not isinstance(task, dict):
            raise ProducerError("Every local-task registry entry must be an object")
        allowed_fields = {"task_id", "status", "receipt_path", "source_code", "source_sha256", "source_path", "document_date", "market", "page_count", "origin_run_id", "origin_artifact_id", "pages", "model", "timeout_seconds"}
        if set(task) - allowed_fields:
            raise ProducerError("Task registry entry contains unsupported fields")
        task_id = task.get("task_id")
        if not isinstance(task_id, str) or not TASK_ID_RE.fullmatch(task_id) or task_id in seen:
            raise ProducerError("Task IDs must be unique lowercase safe identifiers")
        seen.add(task_id)
        if task.get("status") not in {"ready", "complete", "disabled"}:
            raise ProducerError(f"Unsupported task lifecycle status for {task_id}")
        if task.get("status") == "ready":
            required = {
                "receipt_path", "source_code", "source_sha256", "source_path",
                "document_date", "market", "page_count", "origin_run_id",
                "origin_artifact_id", "pages",
            }
            if required - set(task):
                raise ProducerError(f"Ready task {task_id} is missing required source identity fields")
            if not isinstance(task["receipt_path"], str) or not task["receipt_path"].startswith(
                "data/source_intake/verified_input_bundle_receipts/"
            ):
                raise ProducerError(f"Ready task {task_id} must reference a canonical verified receipt")
            for field in ("origin_run_id", "origin_artifact_id", "page_count"):
                if type(task[field]) is not int or task[field] < 1:
                    raise ProducerError(f"Ready task {task_id} has invalid {field}")
            pages = task["pages"]
            if (not isinstance(pages, list) or not pages
                    or any(type(page) is not int or page < 1 or page > task["page_count"] for page in pages)
                    or len(set(pages)) != len(pages)):
                raise ProducerError(f"Ready task {task_id} has an invalid page allowlist")
            if not re.fullmatch(r"[0-9a-f]{64}", str(task["source_sha256"])):
                raise ProducerError(f"Ready task {task_id} has an invalid source SHA-256")
            for field in ("source_code", "source_path", "document_date", "market"):
                if not isinstance(task[field], str) or not task[field].strip():
                    raise ProducerError(f"Ready task {task_id} has an invalid {field}")
            if task["market"] != "PL":
                raise ProducerError(f"Ready task {task_id} is outside the approved Polish-market scope")
            if task.get("model", "qwen2.5:7b-instruct") != "qwen2.5:7b-instruct":
                raise ProducerError(f"Ready task {task_id} selects an unapproved local model")
            timeout = task.get("timeout_seconds", 1200)
            if type(timeout) is not int or not 30 <= timeout <= 1200:
                raise ProducerError(f"Ready task {task_id} has an invalid timeout")
    return tasks


def _safe_archive_pages(archive_bytes: bytes, receipt: dict[str, Any]) -> dict[str, bytes]:
    try:
        archive = zipfile.ZipFile(io.BytesIO(archive_bytes))
    except zipfile.BadZipFile as exc:
        raise ProducerError("Origin artifact is not a valid ZIP archive") from exc
    expected = {entry["file"] for entry in receipt["page_text_files"]}
    matches: dict[str, bytes] = {}
    seen: set[str] = set()
    total = 0
    with archive:
        entries = archive.infolist()
        if not entries or len(entries) > MAX_FILES:
            raise ProducerError("Origin archive has an invalid member count")
        for entry in entries:
            name = entry.filename
            path = PurePosixPath(name)
            raw_parts = name.rstrip("/").split("/")
            mode = (entry.external_attr >> 16) & 0xFFFF
            if (not name or name.startswith("/") or "\\" in name or "\x00" in name
                    or re.match(r"^[A-Za-z]:", name)
                    or any(part in {"", ".", ".."} or part.endswith((".", " ")) or ":" in part for part in raw_parts)
                    or path.is_absolute() or name in seen or (mode & 0o170000) == 0o120000):
                raise ProducerError("Origin archive contains an unsafe, duplicate or symbolic-link path")
            seen.add(name)
            if entry.is_dir():
                continue
            total += entry.file_size
            if entry.file_size < 0 or total > MAX_UNPACKED_BYTES:
                raise ProducerError("Origin archive exceeds the unpacked size limit")
            page_match = PAGE_RE.fullmatch(path.name)
            if page_match and path.parent.name == "page-text":
                if path.name not in expected or path.name in matches:
                    raise ProducerError("Origin archive contains an unexpected or duplicate page-text file")
                data = archive.read(entry)
                if len(data) != entry.file_size or len(data) > MAX_PAGE_BYTES:
                    raise ProducerError("Origin page-text size is invalid")
                validate_receipt_page_text(receipt, page_number=int(page_match.group(1)), page_text=data)
                matches[path.name] = data
    if set(matches) != expected:
        raise ProducerError("Origin artifact does not contain the exact trusted page-text inventory")
    return matches


def build_task_bundle(task: dict[str, Any], receipt: dict[str, Any], archive_bytes: bytes, output_dir: Path) -> dict[str, Any]:
    validate_receipt_payload(receipt)
    task_id = task.get("task_id")
    if not isinstance(task_id, str) or not TASK_ID_RE.fullmatch(task_id):
        raise ProducerError("Task ID is not a safe identifier")
    if not isinstance(task.get("pages"), list) or not task["pages"] or any(
        type(page) is not int or page < 1 or page > receipt["page_count"] for page in task["pages"]
    ) or len(set(task["pages"])) != len(task["pages"]):
        raise ProducerError("Task page allowlist is invalid")
    if hashlib.sha256(archive_bytes).hexdigest() != receipt["origin_artifact_digest"].removeprefix("sha256:"):
        raise ProducerError("Downloaded origin ZIP does not match the canonical GitHub artifact digest")
    if len(archive_bytes) != receipt["origin_archive_size_bytes"]:
        raise ProducerError("Downloaded origin ZIP size does not match the canonical receipt")
    page_text = _safe_archive_pages(archive_bytes, receipt)
    if output_dir.exists():
        raise ProducerError("Task output directory already exists; refusing to overwrite")
    output_dir.mkdir(parents=True)
    (output_dir / "input/page-text").mkdir(parents=True)
    for name, data in page_text.items():
        (output_dir / "input/page-text" / name).write_bytes(data)
    manifest = {
        "kind": "dkb_existing_page_text_input_bundle",
        "source_code": receipt["source_code"],
        "source_sha256": receipt["source_sha256"],
        "source_path": receipt["source_path"],
        "document_date": receipt["document_date"],
        "market": receipt["market"],
        "page_count": receipt["page_count"],
        "pages": sorted(page_text),
        "extraction_reused": True,
        "pdf_reextracted": False,
        "origin_artifact_id": receipt["origin_artifact_id"],
        "artifact_sha256": receipt["origin_artifact_digest"].removeprefix("sha256:"),
        "provenance_receipt_path": task["receipt_path"],
        "provenance_receipt_sha256": receipt["receipt_sha256"],
    }
    (output_dir / "input/manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (output_dir / "input/provenance-receipt.json").write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    task_json = {
        "schema_version": 1,
        "kind": "dkb_local_ollama_task",
        "task_id": task["task_id"],
        "manifest": "input/manifest.json",
        "page_text_dir": "input/page-text",
        "output_dir": "candidates",
        "pages": task["pages"],
        "model": task.get("model", "qwen2.5:7b-instruct"),
        "timeout_seconds": task.get("timeout_seconds", 1200),
    }
    if task_json["model"] != "qwen2.5:7b-instruct" or type(task_json["timeout_seconds"]) is not int or not 30 <= task_json["timeout_seconds"] <= 1200:
        raise ProducerError("Task model or timeout is outside the fixed local worker contract")
    for page in task["pages"]:
        if f"page-{page:02d}.txt" not in page_text:
            raise ProducerError(f"Task references page {page} missing from the trusted receipt")
    (output_dir / "task.json").write_text(json.dumps(task_json, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {"task_id": task["task_id"], "page_count": len(task["pages"]), "source_code": receipt["source_code"]}


def publish_one(root: Path, output_root: Path, token: str) -> dict[str, Any]:
    tasks = load_task_registry(root)
    ready = [task for task in tasks if task["status"] == "ready"]
    if not ready:
        return {"status": "no_eligible_tasks", "published": False}
    if len(ready) > 1:
        ready.sort(key=lambda task: task["task_id"])
    task = ready[0]
    receipt = load_verified_source_text_receipt(root, task["receipt_path"])
    validate_receipt_source_identity(
        receipt,
        source_code=task["source_code"],
        source_sha256=task["source_sha256"],
        source_path=task["source_path"],
        document_date=task["document_date"],
        market=task["market"],
        page_count=task["page_count"],
        origin_artifact_id=task["origin_artifact_id"],
    )
    if receipt["origin_workflow_run_id"] != task["origin_run_id"]:
        raise ProducerError("Registry origin run ID does not match the canonical source receipt")
    run = _json_request(f"/repos/{REPOSITORY}/actions/runs/{task['origin_run_id']}", token)
    if (run.get("status") != "completed" or run.get("conclusion") != "success"
            or run.get("head_branch") != "main"
            or run.get("head_sha") != receipt["origin_workflow_run_sha"]):
        raise ProducerError("Origin workflow run is not the exact successful main-branch run in the receipt")
    artifact = _json_request(f"/repos/{REPOSITORY}/actions/artifacts/{task['origin_artifact_id']}", token)
    workflow_run = artifact.get("workflow_run")
    run_repository = run.get("repository")
    if not isinstance(workflow_run, dict) or not isinstance(run_repository, dict):
        raise ProducerError("Origin run or artifact repository metadata is missing")
    if (artifact.get("id") != task["origin_artifact_id"] or artifact.get("expired") is True
            or artifact.get("name") != receipt["origin_artifact_name"]
            or artifact.get("digest") != receipt["origin_artifact_digest"]
            or workflow_run.get("id") != task["origin_run_id"]
            or workflow_run.get("head_branch") != "main"
            or workflow_run.get("head_sha") != receipt["origin_workflow_run_sha"]
            or workflow_run.get("repository_id") != run_repository.get("id")):
        raise ProducerError("Origin artifact metadata does not match the canonical receipt")
    archive_bytes = _request(
        f"/repos/{REPOSITORY}/actions/artifacts/{task['origin_artifact_id']}/zip",
        token,
    )
    artifact_name = f"{ARTIFACT_PREFIX}{task['task_id']}"
    page = 1
    while page <= 100:
        existing = _json_request(f"/repos/{REPOSITORY}/actions/artifacts?per_page=100&page={page}", token).get("artifacts", [])
        if not isinstance(existing, list):
            raise ProducerError("GitHub artifact listing has an invalid shape")
        if any(isinstance(item, dict) and item.get("name") == artifact_name for item in existing):
            return {"status": "already_published", "published": False, "task_id": task["task_id"]}
        if len(existing) < 100:
            break
        page += 1
    else:
        raise ProducerError("Artifact history exceeds the safe duplicate-check pagination limit")
    output_dir = output_root / task["task_id"]
    result = build_task_bundle(task, receipt, archive_bytes, output_dir)
    return {
        "status": "published_ready",
        "published": True,
        "task_id": task["task_id"],
        "artifact_name": artifact_name,
        "bundle_directory": str(output_dir),
        **result,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--output-root", type=Path, required=True)
    args = parser.parse_args()
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        raise SystemExit("GITHUB_TOKEN is required; the local Ollama worker never receives it")
    try:
        result = publish_one(args.root.resolve(), args.output_root.resolve(), token)
    except (ProducerError, OSError, ValueError) as exc:
        print(f"AE task producer error: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=2))
    output = os.environ.get("GITHUB_OUTPUT")
    if output:
        with open(output, "a", encoding="utf-8") as handle:
            handle.write(f"has_task={'true' if result.get('published') else 'false'}\n")
            if result.get("published"):
                handle.write(f"task_id={result['task_id']}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
