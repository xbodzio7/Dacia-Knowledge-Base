#!/usr/bin/env python3
"""Read-only, state-aware task planner for the DKB Autonomous Engine."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_STATE = ROOT / "project" / "state.json"


def _local_references(package: dict[str, Any]) -> list[str]:
    refs = []
    for key in ("report_path", "ledger_path", "validator_path", "test_path", "manifest_path", "source_path"):
        value = package.get(key)
        if isinstance(value, str) and value and "://" not in value:
            refs.append(value)
    for value in package.get("source_paths", []):
        if isinstance(value, str) and value and "://" not in value:
            refs.append(value)
    return list(dict.fromkeys(refs))


def build_plan(state: dict[str, Any], root: Path = ROOT) -> dict[str, Any]:
    package = state.get("next_package")
    if not isinstance(package, dict) or not package:
        return {"schema_version": 1, "status": "blocked_no_next_package",
                "phase": state.get("phase"), "package": None, "next_action": None,
                "outstanding_steps": [], "missing_paths": [],
                "execution_boundary": "planning_only"}
    progress = package.get("progress")
    progress = progress if isinstance(progress, dict) else {}
    outstanding = [x for x in progress.get("outstanding_steps", [])
                    if isinstance(x, str) and x.strip()]
    refs = _local_references(package)
    missing = [x for x in refs if not (root / x).is_file()]
    action = progress.get("next_action")
    if not isinstance(action, str) or not action.strip():
        action = outstanding[0] if outstanding else None
    package_status = package.get("status", "unknown")
    if missing:
        status = "blocked_missing_repository_artifacts"
    elif package_status == "planned" and (outstanding or action):
        # A selected, fully referenced package is a valid queue item. It is not
        # executable until a maintainer activates it, but it must not abort the
        # orchestration job before the independent PR-validation dispatcher.
        status = "queued_for_activation"
    elif package_status not in {"active", "implementation_in_progress", "in_progress"}:
        status = "blocked_package_not_active"
    elif not outstanding and not action:
        status = "blocked_no_recorded_next_action"
    else:
        status = "ready_for_maintainer"
    return {
        "schema_version": 1, "status": status, "phase": state.get("phase"),
        "package": {"id": package.get("package_id"), "name": package.get("name"),
                    "kind": package.get("kind"), "status": package_status,
                    "goal": package.get("goal")},
        "next_action": action, "outstanding_steps": outstanding,
        "referenced_artifacts": refs, "missing_paths": missing,
        "execution_boundary": "planning_only",
        "capabilities_used": ["read_canonical_project_state", "select_declared_next_package",
                              "check_referenced_repository_artifacts", "summarize_recorded_next_action"],
        "not_performed": ["no_source_download_or_browser_automation", "no_pdf_extraction_or_data_import",
                          "no_repository_file_mutation", "no_branch_or_pull_request_creation",
                          "no_merge_or_branch_protection_change"],
    }


def planner_exit_code(plan: dict[str, Any]) -> int:
    """Queued packages are a successful orchestration result, not task execution."""
    return 0 if plan.get("status") in {"ready_for_maintainer", "queued_for_activation"} else 2


def render_markdown(plan: dict[str, Any]) -> str:
    package = plan.get("package") or {}
    lines = [
        "## DKB Autonomous Engine — canonical task plan", "",
        f"- Planner status: **{plan.get('status')}**",
        f"- Project phase: {plan.get('phase') or 'not recorded'}",
        f"- Package: {package.get('name') or 'none'}",
        f"- Package ID: {package.get('id') or 'none'}",
        f"- Package kind/status: {package.get('kind') or 'unknown'} / {package.get('status') or 'unknown'}",
        "", "### Next recorded action", "", plan.get("next_action") or "No next action is recorded.",
        "", "### Outstanding steps", "",
    ]
    outstanding = plan.get("outstanding_steps") or []
    lines.extend([f"- {x}" for x in outstanding] or ["- None recorded."])
    missing = plan.get("missing_paths") or []
    lines.extend(["", "### Artifact checks", ""])
    lines.extend([f"- MISSING: {x}" for x in missing] if missing else ["- All referenced local artifacts exist."])
    if plan.get("status") == "queued_for_activation":
        lines.extend(["", "> Queue item is valid and its prerequisites exist. The package remains non-executable until explicitly activated; the engine will continue independent PR-validation dispatch."])
    lines.extend(["", "> Read-only planner: it reports canonical state; it does not execute the task or claim browser/AI-agent capabilities inside GitHub Actions.", ""])
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--state", type=Path, default=DEFAULT_STATE)
    parser.add_argument("--format", choices=("json", "markdown"), default="json")
    args = parser.parse_args()
    try:
        state = json.loads(args.state.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise SystemExit(f"Cannot read canonical project state: {exc}") from exc
    if not isinstance(state, dict):
        raise SystemExit("Canonical project state must contain a JSON object.")
    plan = build_plan(state, args.state.resolve().parents[1])
    print(render_markdown(plan) if args.format == "markdown" else json.dumps(plan, ensure_ascii=False, indent=2))
    return planner_exit_code(plan)


if __name__ == "__main__":
    raise SystemExit(main())
