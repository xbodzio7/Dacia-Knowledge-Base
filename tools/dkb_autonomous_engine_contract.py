from __future__ import annotations

import argparse
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github" / "workflows" / "dkb-autonomous-engine.yml"


def check() -> None:
    content = WORKFLOW.read_text(encoding="utf-8")
    required = (
        'cron: "7,17,27,37,47,57 * * * *"',
        "workflow_dispatch:",
        "  actions: write",
        "  contents: read",
        "  pull-requests: read",
        'if: github.ref == \'refs/heads/main\'',
        'const workflows = ["quality.yml", "repository-baselines.yml"]',
        "github.rest.actions.createWorkflowDispatch({",
        "run.head_sha === headSha",
        "pr.draft || pr.base?.ref !== \"main\"",
        "pr.head?.repo?.full_name !== `",
        "persist-credentials: false",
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
    if missing or present:
        details = []
        if missing:
            details.append("missing safety markers: " + ", ".join(missing))
        if present:
            details.append("forbidden capabilities found: " + ", ".join(present))
        raise SystemExit("DKB Autonomous Engine contract failed: " + "; ".join(details))


def main() -> int:
    parser = argparse.ArgumentParser(description="Check DKB Autonomous Engine workflow safety.")
    parser.add_argument("--check", action="store_true", help="run the read-only contract check")
    parser.parse_args()
    check()
    print("DKB Autonomous Engine workflow safety contract: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
