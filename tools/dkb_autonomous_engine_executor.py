#!/usr/bin/env python3
"""Run an explicitly allowlisted, read-only DKB task for the canonical AE package."""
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

# The cennik evidence runner delegates its six importer-contract checks to
# official_cennik_current_master_contract_audit.py; keep that dependency explicit.
# The canonical cennik package is already active. Run its fixed read-only
# reconciliation for queued and active plans; never treat this as a data import.
PREFLIGHT_REGISTRY: dict[str, tuple[str, ...]] = {
    "latest_official_cennik_current_state_reconciliation_20261215_001": (
        "official_cennik_current_state_reconciliation.py",
        "--json",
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


def preflight_spec(plan: dict[str, Any]) -> tuple[str, ...] | None:
    if plan.get("status") not in {"queued_for_activation", "ready_for_maintainer"}:
        return None
    package = plan.get("package")
    if not isinstance(package, dict):
        return None
    package_id = package.get("id")
    if not isinstance(package_id, str) or package.get("kind") != "current_cennik_reconciliation":
        return None
    return PREFLIGHT_REGISTRY.get(package_id)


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
    ]
    if result.get("execution_boundary") == "read_only_prerequisite_check":
        lines.extend([
            "> This is a read-only current-cennik evidence reconciliation. It verifies all six archived PDF identities and page counts, requires retained page-level review evidence for every physical page, fingerprints current master inputs, and runs the six fixed model-specific importer contract checks. It reuses existing reports and does not extract/render PDFs, apply imports, mutate master data, create branches/PRs, or resolve named semantic deferrals.",
            "",
        ])
    else:
        lines.extend([
            "> This executor runs only the fixed, read-only PDF documentary-ledger validator. It does not download sources, extract PDFs, import master data, mutate repository files, create PRs, or merge changes.",
            "",
        ])
    return "\n".join(lines)


def run(state_path: Path, root: Path) -> dict[str, Any]:
    try:
        state = json.loads(state_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return {"status": "blocked_invalid_state", "error": str(exc), "exit_code": 2}
    if not isinstance(state, dict):
        return {"status": "blocked_invalid_state", "error": "state must be a JSON object", "exit_code": 2}

    plan = build_plan(state, root)
    package = plan.get("package") or {}
    package_id = package.get("id")
    preflight = preflight_spec(plan)
    spec = preflight if preflight is not None else execution_spec(plan)
    if spec is None:
        return {
            "status": "skipped_no_allowlisted_executor",
            "package_id": package_id,
            "planner_status": plan.get("status"),
            "exit_code": 0,
        }

    is_preflight = preflight is not None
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
            "status": "preflight_failed" if is_preflight else "failed",
            "package_id": package_id,
            "executor": "official-cennik-current-state-reconciliation" if is_preflight else "pdf-source-documentary-evidence-ledger",
            "error": str(exc),
            "exit_code": 1,
            "execution_boundary": "read_only_prerequisite_check" if is_preflight else "allowlisted_read_only_validator",
        }
    return {
        "status": (
            ("preflight_success" if completed.returncode == 0 else "preflight_failed")
            if is_preflight else
            ("success" if completed.returncode == 0 else "failed")
        ),
        "package_id": package_id,
        "executor": "official-cennik-current-state-reconciliation" if is_preflight else "pdf-source-documentary-evidence-ledger",
        "exit_code": completed.returncode,
        "stdout": completed.stdout[-4000:],
        "stderr": completed.stderr[-4000:],
        "execution_boundary": "read_only_prerequisite_check" if is_preflight else "allowlisted_read_only_validator",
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
