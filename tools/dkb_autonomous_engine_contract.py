from __future__ import annotations

import argparse
import tempfile
from pathlib import Path

from dkb_autonomous_engine_planner import build_plan, planner_exit_code
from dkb_autonomous_engine_executor import EXECUTOR_REGISTRY, PREFLIGHT_REGISTRY, execution_spec, preflight_spec


ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github" / "workflows" / "dkb-autonomous-engine.yml"
PLANNER = ROOT / "tools" / "dkb_autonomous_engine_planner.py"
EXECUTOR = ROOT / "tools" / "dkb_autonomous_engine_executor.py"
CENNIK_PREFLIGHT = ROOT / "tools" / "official_cennik_current_source_preflight.py"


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
        assert planner_exit_code(plan) == 0
        assert plan["package"]["id"] == "sample-package"
        assert plan["next_action"] == "Review existing evidence."
        assert plan["missing_paths"] == []

        queued = {
            "phase": "contract-test",
            "next_package": {
                **sample["next_package"],
                "status": "planned",
            },
        }
        queued_plan = build_plan(queued, root)
        assert queued_plan["status"] == "queued_for_activation"
        assert planner_exit_code(queued_plan) == 0
        assert execution_spec(queued_plan) is None

        missing = dict(sample)
        missing["next_package"] = dict(sample["next_package"])
        missing["next_package"]["report_path"] = "reports/missing.json"
        blocked = build_plan(missing, root)
        assert blocked["status"] == "blocked_missing_repository_artifacts"
        assert planner_exit_code(blocked) == 2
        assert blocked["missing_paths"] == ["reports/missing.json"]

        empty = build_plan({"phase": "contract-test"}, root)
        assert empty["status"] == "blocked_no_next_package"
        assert planner_exit_code(empty) == 2

        completed = {
            "phase": "contract-test",
            "next_package": {
                **sample["next_package"],
                "status": "complete",
            },
        }
        completed_plan = build_plan(completed, root)
        assert completed_plan["status"] == "blocked_package_not_active"
        assert planner_exit_code(completed_plan) == 2


def _check_executor_contract() -> None:
    known = {
        "status": "ready_for_maintainer",
        "package": {"id": "pdf_existing_documentary_evidence_reconciliation_20261213_001"},
    }
    spec = execution_spec(known)
    assert spec is not None
    assert spec[0] == "pdf_source_documentary_evidence_ledger.py"
    assert "--ledger" in spec
    assert "--sources" in spec

    unknown = {
        "status": "ready_for_maintainer",
        "package": {"id": "unregistered-package"},
    }
    assert execution_spec(unknown) is None
    assert execution_spec({"status": "blocked_no_next_package"}) is None

    queued_cennik = {
        "status": "queued_for_activation",
        "package": {
            "id": "latest_official_cennik_current_state_reconciliation_20261215_001",
            "kind": "source_cennik_reconciliation",
            "status": "planned",
        },
    }
    preflight = preflight_spec(queued_cennik)
    assert preflight == ("official_cennik_current_source_preflight.py",)
    assert preflight_spec({
        "status": "queued_for_activation",
        "package": {"id": "unregistered-package", "kind": "source_cennik_reconciliation"},
    }) is None
    assert preflight_spec({
        "status": "queued_for_activation",
        "package": {
            "id": "latest_official_cennik_current_state_reconciliation_20261215_001",
            "kind": "other",
        },
    }) is None
    assert preflight_spec({"status": "blocked_no_next_package"}) is None


CI_EFFICIENCY_WORKFLOWS = (
    ".github/workflows/sandero-stepway-ecog120-automatic-reporting.yml",
    ".github/workflows/jogger-hybrid155-automatic-reporting.yml",
    ".github/workflows/jogger-tce110-manual-reporting.yml",
    ".github/workflows/jogger-ecog120-automatic-reporting.yml",
    ".github/workflows/jogger-ecog120-manual-reporting.yml",
    ".github/workflows/configuration-selection-export.yml",
    ".github/workflows/configuration-comparison-bundle.yml",
    ".github/workflows/configuration-comparison-html.yml",
    ".github/workflows/configuration-shortlist-html.yml",
    ".github/workflows/configuration-comparison-workbook.yml",
    ".github/workflows/data-product-release-download.yml",
    ".github/workflows/data-product-release.yml",
    ".github/workflows/configuration-shortlist.yml",
    ".github/workflows/sandero-ecog120-manual-reporting.yml",
)


def _check_ci_efficiency_contract() -> None:
    for relative in CI_EFFICIENCY_WORKFLOWS:
        workflow = (ROOT / relative).read_text(encoding="utf-8")
        required = (
            f'      - "{relative}"',
            '      - ".github/actions/**"',
            '      - "tools/**"',
            '      - "!tools/dkb_autonomous_engine_*.py"',
            "  workflow_dispatch:",
        )
        missing = [marker for marker in required if marker not in workflow]
        if missing:
            raise SystemExit(
                f"CI efficiency contract failed for {relative}: missing {missing}"
            )
        if '      - ".github/workflows/**"' in workflow:
            raise SystemExit(
                f"CI efficiency contract failed for {relative}: broad workflow wildcard remains"
            )
        if workflow.index('      - "tools/**"') > workflow.index('      - "!tools/dkb_autonomous_engine_*.py"'):
            raise SystemExit(
                f"CI efficiency contract failed for {relative}: negative path must follow positive tools path"
            )


def check() -> None:
    content = WORKFLOW.read_text(encoding="utf-8")
    required = (
        'cron: "7,17,27,37,47,57 * * * *"',
        "workflow_dispatch:",
        "  push:",
        "      - main",
        '      - ".github/workflows/dkb-autonomous-engine.yml"',
        '      - "project/state.json"',
        '      - "tools/dkb_autonomous_engine_*.py"',
        "  actions: write",
        "  contents: read",
        "  pull-requests: read",
        "if: github.ref == 'refs/heads/main'",
        "branches:",
        "paths:",
        'const workflows = ["quality.yml", "repository-baselines.yml"]',
        "github.rest.actions.createWorkflowDispatch({",
        "run.head_sha === headSha",
        'pr.draft || pr.base?.ref !== "main"',
        "pr.head?.repo?.full_name !==",
        "persist-credentials: false",
        "python tools/dkb_autonomous_engine_planner.py --format markdown",
        "python tools/dkb_autonomous_engine_executor.py --format markdown",
        "def preflight_spec(plan: dict[str, Any])",
        '"latest_official_cennik_current_state_reconciliation_20261215_001"',
        '"official_cennik_current_source_preflight.py"',
        '"read_only_prerequisite_check"',
        '"preflight_success"',
        '"preflight_failed'",
        'name: Dispatch the fixed Sandero render-only package when eligible',
        'const packageId = "sandero_brochure_visual_inventory_and_source_to_master_reconciliation_20261214_001"',
        'const expectedSha = "adee5017a405a22dffaca0555b47b84b718f2166534652c9863ba2f97f325f97"',
        'const expectedPath = "PDF/Broszury/DACIA SANDERO broszura 20260202.pdf"',
        'const workflowId = "sandero-brochure-render-only.yml"',
        'event: "workflow_dispatch"',
        'inputs: { package_id: packageId }',
        'const prior = (data.workflow_runs || []).find(run => run.head_sha === context.sha)',
        'if (prior)',
        'fs.existsSync(expectedPath)',
        "shell: bash",
        "set -o pipefail",
        '| tee -a "$GITHUB_STEP_SUMMARY"',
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
        '>> "$GITHUB_STEP_SUMMARY"',
    )
    missing = [marker for marker in required if marker not in content]
    present = [marker for marker in forbidden if marker in content]
    if not PLANNER.is_file():
        missing.append("tools/dkb_autonomous_engine_planner.py")
    if not EXECUTOR.is_file():
        missing.append("tools/dkb_autonomous_engine_executor.py")
    if not CENNIK_PREFLIGHT.is_file():
        missing.append("tools/official_cennik_current_source_preflight.py")
    if missing or present:
        details = []
        if missing:
            details.append("missing safety markers: " + ", ".join(missing))
        if present:
            details.append("forbidden capabilities found: " + ", ".join(present))
        raise SystemExit("DKB Autonomous Engine contract failed: " + "; ".join(details))
    _check_planner_contract()
    _check_executor_contract()
    _check_ci_efficiency_contract()


def main() -> int:
    parser = argparse.ArgumentParser(description="Check the DKB Autonomous Engine safety and planner contracts.")
    parser.add_argument("--check", action="store_true", help="run read-only contract checks")
    parser.parse_args()
    check()
    print("DKB Autonomous Engine workflow and planner contracts: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
