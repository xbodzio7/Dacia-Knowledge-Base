#!/usr/bin/env python3
"""Run one explicitly allowlisted, read-only DKB task for the canonical AE package."""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

from dkb_autonomous_engine_planner import build_plan

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_STATE = ROOT / "project" / "state.json"

# Each entry is an exact package-to-command binding. Never accept shell text,
# arbitrary script paths, or command arguments from project state or PR content.
EXECUTOR_REGISTRY: dict[str, tuple[str, ...]] = {
    "pdf_existing_documentary_evidence_reconciliation_20261213_001": (
        "pdf_source_documentary_evidence_ledger.py",
        "--ledger",
        "data/reporting/pdf_source_documentary_evidence_ledger_20261213_001.json",
        "--sources",
        "data/master/sources.csv",
        "--root",
        ".",
    ),
}


def execution_spec(plan: dict[str, Any]) -> tuple[str, ...] | None:
    if plan.get("status") != "ready_for_maintainer":
        return None
    package = plan.get("package")
    if not isinstance(package, dict):
        return None
    package_id = package.get("id")
    if not isinstance(package_id, str):
        return None
    return EXECUTOR_REGISTRY.get(package_id)


def _markdown(result: dict[str, Any]) -> str:
    lines = [
        "## DKB Autonomous Engine — allowlisted execution",
        "",
        f"- Package: `{result.get('package_id') or 'none'}`",
        f"- Executor: `{result.get('executor') or 'none'}`",
        f"- Result: **{result['status']}**",
        f"- Exit code: `{result.get('exit_code')}`",
        "",
        "### Validator output",
        "",
        "```text",
        (result.get("stdout") or result.get("stderr") or "No output.")[:4000],
        "```",
        "",
        "> This executor runs only the fixed, read-only PDF documentary-ledger validator. It does not download sources, extract PDFs, import master data, mutate repository files, create PRs, or merge changes.",
        "",
    ]
    return "\n".join(lines)


def run(state_path: Path, root: Path) -> dict[str, Any]:
    try:
        state = json.loads(state_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return {"status": "blocked_invalid_state", "error": str(exc), "exit_code": 2}
    if not isinstance(state, dict):
        return {"status": "blocked_invalid_state", "error": "state must be a JSON object", "exit_code": 2}

    plan = build_plan(state, root)
    spec = execution_spec(plan)
    package = plan.get("package") or {}
    package_id = package.get("id")
    if spec is None:
        return {
            "status": "blocked_no_allowlisted_executor",
            "package_id": package_id,
            "planner_status": plan.get("status"),
            "exit_code": 2,
        }

    command = [sys.executable, str(root / "tools" / spec[0]), *spec[1:]]
    try:
        completed = subprocess.run(
            command,
            cwd=root,
            check=False,
            capture_output=True,
            text=True,
            timeout=180,
            shell=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {
            "status": "failed",
            "package_id": package_id,
            "executor": "pdf-source-documentary-evidence-ledger",
            "error": str(exc),
            "exit_code": 1,
        }
    return {
        "status": "success" if completed.returncode == 0 else "failed",
        "package_id": package_id,
        "executor": "pdf-source-documentary-evidence-ledger",
        "exit_code": completed.returncode,
        "stdout": completed.stdout[-4000:],
        "stderr": completed.stderr[-4000:],
        "execution_boundary": "allowlisted_read_only_validator",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--state", type=Path, default=DEFAULT_STATE)
    parser.add_argument("--format", choices=("json", "markdown"), default="markdown")
    args = parser.parse_args()
    root = args.state.resolve().parents[1]
    result = run(args.state, root)
    print(_markdown(result) if args.format == "markdown" else json.dumps(result, ensure_ascii=False, indent=2))
    return int(result.get("exit_code", 1))


if __name__ == "__main__":
    raise SystemExit(main())
