from __future__ import annotations

import argparse
import tempfile
from pathlib import Path

from dkb_autonomous_engine_planner import build_plan


ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github" / "workflows" / "dkb-autonomous-engine.yml"
PLANNER = ROOT / "tools" / "dkb_autonomous_engine_planner.py"


def _check_planner_contract() -> None:
    with tempfile.TemporaryDirectory() as temporary:
        root = Path(temporary)
        (root / "reports").mkdir()
        (root / "reports" / "evidence.json").write_text("{}", encoding="utf-8")
        sample = {
            "phase": "contract-test",
            "next_package": {
                "package_id": "sample-package",
                "name": "Sample package",
                "kind": "reliability_guard",
                "status": "active",
                "goal": "Exercise deterministic planning.",
                "progress": {
                    "outstanding_steps": ["Review existing evidence."],
                    "next_action": "Review existing evidence.",
                },
                "report_path": "reports/evidence.json",
            },
        }
        plan = build_plan(sample, root)
        assert plan["status"] == "ready_for_maintainer"
        assert plan["package"]["id"] == "sample-package"
        assert plan["next_action"] == "Review existing evidence."
        assert plan["missing_paths"] == []

        missing = dict(sample)
        missing["next_package"] = dict(sample["next_package"])
        missing["next_package"]["report_path"] = "reports/missing.json"
        blocked = build_plan(missing, root)
        assert blocked["status"] == "blocked_missing_repository_artifacts"
        assert blocked["missing_paths"] == ["reports/missing.json"]

        empty = build_plan({"phase": "contract-test"}, root)
        assert empty["status"] == "blocked_no_next_package"


def check() -> None:
    content = WORKFLOW.read_text(encoding="utf-8")
    required = (
        'cron: "7,17,27,37,47,57 * * * *"',
        "workflow_dispatch:",
        "  actions: write",
        "  contents: read",
        "  pull-requests: read",
        "if: github.ref == 'refs/heads/main'",
        'const workflows = ["quality.yml", "repository-baselines.yml"]',
        "github.rest.actions.createWorkflowDispatch({",
        "run.head_sha === headSha",
        'pr.draft || pr.base?.ref !== "main"',
        "pr.head?.repo?.full_name !==",
        "persist-credentials: false",
        "python tools/dkb_autonomous_engine_planner.py --format markdown",
        '.addHeading("DKB Autonomous Engine — dispatch report")',
        '["Trigger", context.eventName]',
        '["Schedule", context.payload.schedule || "not scheduled"]',
        '["Commit", context.sha]',
        '["Open PRs scanned", String(pullRequests.length)]',
    )
    forbidden = (
        "pull_request_target:",
        "workflow_run:",
        "contents: write",
        "pull-requests: write",
        "github.rest.pulls.merge(",
        "github.rest.repos.updateBranchProtection(",
    )
    missing = [marker for marker in required if marker not in content]
    present = [marker for marker in forbidden if marker in content]
    if not PLANNER.is_file():
        missing.append("tools/dkb_autonomous_engine_planner.py")
    if missing or present:
        details = []
        if missing:
            details.append("missing safety markers: " + ", ".join(missing))
        if present:
            details.append("forbidden capabilities found: " + ", ".join(present))
        raise SystemExit("DKB Autonomous Engine contract failed: " + "; ".join(details))
    _check_planner_contract()


def main() -> int:
    parser = argparse.ArgumentParser(description="Check the DKB Autonomous Engine safety and planner contracts.")
    parser.add_argument("--check", action="store_true", help="run read-only contract checks")
    parser.parse_args()
    check()
    print("DKB Autonomous Engine workflow and planner contracts: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
