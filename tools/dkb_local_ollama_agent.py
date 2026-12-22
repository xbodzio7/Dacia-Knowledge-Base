#!/usr/bin/env python3
"""Persistent, resumable local worker for DKB's existing Ollama candidate runner.

The worker consumes only explicit JSON task files from a local inbox. It invokes
the existing batch runner with validated paths/pages, persists retry state, and
relies on the runner's immutable per-page outputs for resume. It never writes
master data, creates import specs, accesses GitHub credentials, or sends source
text anywhere except a loopback Ollama endpoint.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

TASK_ID_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{2,79}$")
TASK_KIND = "dkb_local_ollama_task"
DEFAULT_MODEL = "qwen2.5:7b-instruct"
MAX_ATTEMPTS = 3
MAX_TIMEOUT_SECONDS = 1200
MIN_POLL_SECONDS = 15
MAX_POLL_SECONDS = 900


class AgentError(RuntimeError):
    """Raised when a local task violates the worker contract."""


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _timestamp(value: datetime | None = None) -> str:
    return (value or _utc_now()).isoformat(timespec="seconds").replace("+00:00", "Z")


def _read_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise AgentError(f"cannot read valid task/state JSON at {path}: {exc}") from exc
    if not isinstance(value, dict):
        raise AgentError(f"JSON document must be an object: {path}")
    return value


def _atomic_json(path: Path, value: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + f".{os.getpid()}.{time.time_ns()}.tmp")
    with temporary.open("x", encoding="utf-8", newline="\n") as handle:
        json.dump(value, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    os.replace(temporary, path)


def _inside(root: Path, relative: str, label: str) -> Path:
    if not isinstance(relative, str) or not relative.strip():
        raise AgentError(f"{label} must be a non-empty relative path")
    if chr(92) in relative or re.match(r"^[A-Za-z]:", relative):
        raise AgentError(f"{label} must use a relative POSIX-style path")
    candidate = Path(relative)
    if candidate.is_absolute() or any(part in {"..", ""} for part in candidate.parts):
        raise AgentError(f"{label} must stay inside the configured work root")
    resolved_root = root.resolve()
    resolved = (resolved_root / candidate).resolve()
    if resolved != resolved_root and resolved_root not in resolved.parents:
        raise AgentError(f"{label} escapes the configured work root")
    return resolved


def validate_task(task: dict[str, Any], work_root: Path) -> dict[str, Any]:
    required = {
        "schema_version", "kind", "task_id", "manifest", "page_text_dir",
        "output_dir", "pages",
    }
    missing = required - set(task)
    if missing:
        raise AgentError(f"task is missing required fields: {sorted(missing)}")
    allowed = required | {"model", "timeout_seconds"}
    unknown = set(task) - allowed
    if unknown:
        raise AgentError(f"task contains unsupported fields: {sorted(unknown)}")
    if task["schema_version"] != 1 or task["kind"] != TASK_KIND:
        raise AgentError("unsupported local Ollama task contract")
    task_id = task["task_id"]
    if not isinstance(task_id, str) or not TASK_ID_RE.fullmatch(task_id):
        raise AgentError("task_id must be a lowercase safe identifier")
    manifest = _inside(work_root, task["manifest"], "manifest")
    page_dir = _inside(work_root, task["page_text_dir"], "page_text_dir")
    output_dir = _inside(work_root, task["output_dir"], "output_dir")
    if not manifest.is_file():
        raise AgentError(f"task manifest does not exist: {manifest}")
    if not page_dir.is_dir():
        raise AgentError(f"page text directory does not exist: {page_dir}")
    if not isinstance(task["pages"], list) or not task["pages"]:
        raise AgentError("pages must be a non-empty explicit list")
    pages = task["pages"]
    if any(type(page) is not int or page < 1 or page > 500 for page in pages):
        raise AgentError("pages must contain positive physical page numbers")
    if len(set(pages)) != len(pages):
        raise AgentError("pages must not contain duplicates")
    model = task.get("model", DEFAULT_MODEL)
    if model != DEFAULT_MODEL:
        raise AgentError(f"only the installed DKB model is allowed: {DEFAULT_MODEL}")
    timeout = task.get("timeout_seconds", MAX_TIMEOUT_SECONDS)
    if type(timeout) is not int or timeout < 30 or timeout > MAX_TIMEOUT_SECONDS:
        raise AgentError(f"timeout_seconds must be between 30 and {MAX_TIMEOUT_SECONDS}")
    return {
        "task_id": task_id,
        "manifest": manifest,
        "page_text_dir": page_dir,
        "output_dir": output_dir,
        "pages": pages,
        "model": model,
        "timeout_seconds": timeout,
    }


def _load_state(path: Path, task_id: str) -> dict[str, Any]:
    if not path.exists():
        return {
            "schema_version": 1,
            "task_id": task_id,
            "status": "pending",
            "attempts": 0,
            "created_at": _timestamp(),
        }
    state = _read_json(path)
    if state.get("schema_version") != 1 or state.get("task_id") != task_id:
        raise AgentError(f"persisted state identity mismatch: {path}")
    return state


def _verify_candidate_outputs(task: dict[str, Any]) -> dict[str, Any]:
    manifest = _read_json(task["manifest"])
    outputs = []
    total_candidates = 0
    for page in task["pages"]:
        page_text_path = task["page_text_dir"] / f"page-{page:02d}.txt"
        source_text = page_text_path.read_text(encoding="utf-8")
        if not source_text.strip():
            continue
        output_path = task["output_dir"] / f"page-{page:02d}.candidates.json"
        if not output_path.is_file():
            raise AgentError(f"batch runner reported success but output is missing: {output_path.name}")
        result = _read_json(output_path)
        source = result.get("source", {})
        safety = result.get("safety", {})
        expected_hash = hashlib.sha256(source_text.encode("utf-8")).hexdigest()
        if (
            result.get("kind") != "dkb_ollama_semantic_candidates"
            or source.get("source_code") != manifest.get("source_code")
            or source.get("source_sha256") != manifest.get("source_sha256")
            or source.get("page") != page
            or result.get("input_text_sha256") != expected_hash
            or not isinstance(result.get("candidates"), list)
            or safety.get("candidate_only") is not True
            or safety.get("master_data_mutated") is not False
        ):
            raise AgentError(f"candidate output failed local integrity checks: {output_path.name}")
        outputs.append(output_path.name)
        total_candidates += len(result["candidates"])
    return {"output_files": outputs, "candidate_count": total_candidates}


def requeue_failed_task(work_root: Path, task_id: str) -> dict[str, Any]:
    """Explicitly requeue one exhausted task after its cause has been corrected.

    Candidate outputs are deliberately left untouched so the batch runner can
    reuse every previously verified page. The exhausted attempt record is kept
    in recovery_history for auditability.
    """
    if not isinstance(task_id, str) or not TASK_ID_RE.fullmatch(task_id):
        raise AgentError("task_id must be a lowercase safe identifier")
    root = work_root.resolve()
    state_path = root / "agent-state" / f"{task_id}.json"
    if state_path.is_symlink():
        raise AgentError("task state must not be a symbolic link")
    if not state_path.is_file():
        raise AgentError(f"persisted task state does not exist: {state_path.name}")
    state = _load_state(state_path, task_id)
    status = state.get("status")
    if status != "failed_permanent":
        raise AgentError(
            f"only failed_permanent tasks can be requeued; current status is {status!r}"
        )
    history = state.get("recovery_history", [])
    if not isinstance(history, list):
        raise AgentError("persisted recovery_history must be a list")
    history = list(history)
    history.append({
        "status": status,
        "attempts": state.get("attempts"),
        "last_error": state.get("last_error"),
        "last_exit_code": state.get("last_exit_code"),
        "finished_at": state.get("finished_at"),
        "last_stdout": state.get("last_stdout", ""),
        "last_stderr": state.get("last_stderr", ""),
        "requeued_at": _timestamp(),
    })
    state.update({
        "status": "pending",
        "attempts": 0,
        "last_error": None,
        "retry_after": None,
        "last_exit_code": None,
        "last_stdout": "",
        "last_stderr": "",
        "finished_at": None,
        "requeued_at": _timestamp(),
        "recovery_history": history,
    })
    _atomic_json(state_path, state)
    return {
        "task_id": task_id,
        "status": "pending",
        "attempts": 0,
        "recovery_history_count": len(history),
        "candidate_outputs_preserved": True,
    }


def process_task(
    task_path: Path,
    *,
    work_root: Path,
    runner_path: Path,
    python_executable: str = sys.executable,
    now: datetime | None = None,
) -> dict[str, Any]:
    task = validate_task(_read_json(task_path), work_root)
    state_path = work_root / "agent-state" / f"{task['task_id']}.json"
    state = _load_state(state_path, task["task_id"])
    if state.get("status") == "completed":
        return {"task_id": task["task_id"], "status": "already_completed"}
    if state.get("status") == "failed_permanent":
        return {"task_id": task["task_id"], "status": "failed_permanent"}
    current = now or _utc_now()
    retry_after = state.get("retry_after")
    if retry_after:
        try:
            due = datetime.fromisoformat(retry_after.replace("Z", "+00:00"))
        except ValueError as exc:
            raise AgentError("persisted retry_after timestamp is invalid") from exc
        if due > current:
            return {"task_id": task["task_id"], "status": "waiting_for_retry", "retry_after": retry_after}

    if not runner_path.is_file():
        raise AgentError(f"trusted batch runner is missing: {runner_path}")
    state["attempts"] = int(state.get("attempts", 0)) + 1
    state.update({
        "status": "running",
        "started_at": _timestamp(current),
        "last_error": None,
        "retry_after": None,
    })
    _atomic_json(state_path, state)

    command = [
        python_executable,
        str(runner_path.resolve()),
        "--manifest", str(task["manifest"]),
        "--page-text-dir", str(task["page_text_dir"]),
        "--output-dir", str(task["output_dir"]),
        "--pages", ",".join(str(page) for page in task["pages"]),
        "--model", task["model"],
        "--timeout", str(task["timeout_seconds"]),
    ]
    completed = subprocess.run(
        command,
        cwd=work_root,
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    state["finished_at"] = _timestamp()
    state["last_exit_code"] = completed.returncode
    state["last_stdout"] = completed.stdout[-12000:]
    state["last_stderr"] = completed.stderr[-6000:]
    if completed.returncode == 0:
        try:
            verified = _verify_candidate_outputs(task)
        except (AgentError, OSError, json.JSONDecodeError) as exc:
            state["last_error"] = f"output_verification_failed: {exc}"
        else:
            state.update({
                "status": "completed",
                "completed_at": _timestamp(),
                "output_files": verified["output_files"],
                "candidate_count": verified["candidate_count"],
                "master_data_mutated": False,
            })
            _atomic_json(state_path, state)
            return {
                "task_id": task["task_id"], "status": "completed",
                "attempts": state["attempts"], "candidate_count": verified["candidate_count"],
            }

    if state["attempts"] >= MAX_ATTEMPTS:
        state.update({"status": "failed_permanent", "last_error": "retry_limit_reached"})
    else:
        delay = min(300 * (2 ** (state["attempts"] - 1)), 1800)
        state.update({
            "status": "retry_wait",
            "last_error": "batch_runner_failed",
            "retry_after": _timestamp(current + timedelta(seconds=delay)),
        })
    _atomic_json(state_path, state)
    return {
        "task_id": task["task_id"],
        "status": state["status"],
        "attempts": state["attempts"],
        "exit_code": completed.returncode,
        "retry_after": state.get("retry_after"),
    }


def scan_once(task_dir: Path, *, work_root: Path, runner_path: Path) -> list[dict[str, Any]]:
    if not task_dir.is_dir():
        return []
    results = []
    for task_path in sorted(task_dir.glob("*.json")):
        try:
            if task_path.is_symlink():
                raise AgentError("task inbox entries must not be symbolic links")
            result = process_task(task_path, work_root=work_root, runner_path=runner_path)
        except AgentError as exc:
            result = {"task_file": task_path.name, "status": "rejected", "error": str(exc)}
        results.append(result)
        print(json.dumps(result, ensure_ascii=False), flush=True)
    return results


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work-root", type=Path, required=True)
    parser.add_argument("--task-dir", type=Path, default=Path("agent-inbox"))
    parser.add_argument("--runner", type=Path, default=None)
    parser.add_argument("--poll-seconds", type=int, default=60)
    parser.add_argument("--once", action="store_true", help="scan the inbox once and exit")
    parser.add_argument("--requeue-task", help="explicitly requeue one failed_permanent task after a code fix")
    args = parser.parse_args()
    if args.poll_seconds < MIN_POLL_SECONDS or args.poll_seconds > MAX_POLL_SECONDS:
        parser.error(f"--poll-seconds must be between {MIN_POLL_SECONDS} and {MAX_POLL_SECONDS}")
    work_root = args.work_root.resolve()
    if args.requeue_task:
        try:
            print(json.dumps(requeue_failed_task(work_root, args.requeue_task), ensure_ascii=False), flush=True)
            return 0
        except AgentError as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 2
    task_dir = _inside(work_root, str(args.task_dir), "task_dir")
    runner_path = args.runner.resolve() if args.runner else Path(__file__).with_name("dkb_ollama_batch_runner.py")
    try:
        while True:
            scan_once(task_dir, work_root=work_root, runner_path=runner_path)
            if args.once:
                return 0
            time.sleep(args.poll_seconds)
    except KeyboardInterrupt:
        print("DKB local Ollama worker stopped.", flush=True)
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
