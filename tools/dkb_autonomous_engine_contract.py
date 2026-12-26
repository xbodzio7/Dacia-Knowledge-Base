from __future__ import annotations

import argparse
import hashlib
import json
import tempfile
from pathlib import Path
from unittest.mock import patch

from dkb_autonomous_engine_planner import build_plan, planner_exit_code
from dkb_autonomous_engine_executor import EXECUTOR_REGISTRY, _markdown, execution_spec, preflight_spec
from official_cennik_current_source_preflight import validate as validate_cennik_preflight
from official_cennik_current_master_contract_audit import AUDIT_COMMANDS


ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github" / "workflows" / "dkb-autonomous-engine.yml"
BASELINE_REPAIR_WORKFLOW = ROOT / ".github" / "workflows" / "baseline-repair.yml"
PLANNER = ROOT / "tools" / "dkb_autonomous_engine_planner.py"
EXECUTOR = ROOT / "tools" / "dkb_autonomous_engine_executor.py"
CENNIK_PREFLIGHT = ROOT / "tools" / "official_cennik_current_source_preflight.py"
CENNIK_MASTER_AUDIT = ROOT / "tools" / "official_cennik_current_master_contract_audit.py"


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
            "kind": "current_cennik_reconciliation",
            "status": "planned",
        },
    }
    preflight = preflight_spec(queued_cennik)
    assert preflight == ("official_cennik_current_state_reconciliation.py", "--json")
    active_cennik = {
        "status": "ready_for_maintainer",
        "package": {
            "id": "latest_official_cennik_current_state_reconciliation_20261215_001",
            "kind": "current_cennik_reconciliation",
            "status": "active",
        },
    }
    assert preflight_spec(active_cennik) == ("official_cennik_current_state_reconciliation.py", "--json")
    assert execution_spec(active_cennik) is None
    assert preflight_spec({
        "status": "queued_for_activation",
        "package": {"id": "unregistered-package", "kind": "current_cennik_reconciliation"},
    }) is None
    assert preflight_spec({
        "status": "queued_for_activation",
        "package": {
            "id": "latest_official_cennik_current_state_reconciliation_20261215_001",
            "kind": "other",
        },
    }) is None
    assert preflight_spec({"status": "blocked_no_next_package"}) is None
    assert preflight_spec({
        "status": "blocked_package_not_active",
        "package": {
            "id": "latest_official_cennik_current_state_reconciliation_20261215_001",
            "kind": "current_cennik_reconciliation",
        },
    }) is None


def _check_executor_report_completeness() -> None:
    payload = "x" * 5000 + "END-OF-FULL-REPORT"
    rendered = _markdown({
        "package_id": "report-contract",
        "executor": "report-test",
        "status": "success",
        "exit_code": 0,
        "stdout": payload,
    })
    assert payload in rendered
    assert "END-OF-FULL-REPORT" in rendered


def _check_cennik_master_audit_contract() -> None:
    expected = {
        "Duster": ("import_duster_price_list_20261102.py",),
        "Jogger": ("import_jogger_price_list_20261102.py", "--check"),
        "Sandero / Sandero Stepway": ("import_sandero_stepway_price_list_20261102.py", "--check"),
        "Bigster": ("import_bigster_price_list_commercial_matrix_20261001_20261102.py", "--check"),
        "Spring": ("import_spring_my26_price_commercial_matrix_20260206.py", "--check"),
        "Striker": ("import_striker_price_list_commercial_matrix_20261102.py", "--check"),
    }
    assert dict(AUDIT_COMMANDS) == expected
    assert len(AUDIT_COMMANDS) == 6
    assert all("--apply" not in command for _, command in AUDIT_COMMANDS)


def _check_cennik_preflight_contract() -> None:
    models = ("Sandero / Sandero Stepway", "Duster", "Jogger", "Bigster", "Spring", "Striker")
    with tempfile.TemporaryDirectory() as temporary:
        root = Path(temporary)
        (root / "data/source_intake").mkdir(parents=True)
        (root / "data/master").mkdir(parents=True)
        (root / "sources").mkdir()
        current = []
        source_rows = []
        link_rows = ["source_code,configuration_code"]
        configuration_rows = ["code"]
        for index, model in enumerate(models):
            code = f"current_{index}"
            relative = f"sources/{code}.pdf"
            payload = f"archive-{index}".encode()
            (root / relative).write_bytes(payload)
            digest = hashlib.sha256(payload).hexdigest()
            current.append({
                "model": model, "source_code": code, "market": "PL",
                "document_date": "2026-11-02", "repository_path": relative,
                "sha256": digest, "temporal_role": "current",
            })
            source_rows.append(
                f"{code},PL,2026-11-02,{relative},{digest},active"
            )
            config = f"configuration_{index}"
            link_rows.append(f"{code},{config}")
            configuration_rows.append(config)

        historical_code = "historical_old"
        historical = [{
            "source_code": historical_code, "temporal_role": "historical",
            "non_blocking": True, "superseded_by": current[0]["source_code"],
        }]
        source_rows.append(
            f"{historical_code},PL,2026-01-01,sources/historical.pdf,,active"
        )
        manifest = {"current_sources": current, "historical_sources": historical}
        (root / "data/source_intake/official_cennik_source_priority_20261215.json").write_text(
            json.dumps(manifest), encoding="utf-8"
        )
        (root / "data/master/sources.csv").write_text(
            "code,market,document_date,file_path,sha256,status\n"
            + "\n".join(source_rows) + "\n", encoding="utf-8"
        )
        (root / "data/master/source_configurations.csv").write_text(
            "\n".join(link_rows) + "\n", encoding="utf-8"
        )
        (root / "data/master/configurations.csv").write_text(
            "\n".join(configuration_rows) + "\n", encoding="utf-8"
        )

        passed = validate_cennik_preflight(root)
        assert passed["status"] == "pass"
        assert passed["current_source_count"] == 6
        assert passed["historical_source_count"] == 1

        first_source = root / current[0]["repository_path"]
        first_source.write_bytes(b"tampered")
        tampered = validate_cennik_preflight(root)
        assert tampered["status"] == "fail"
        assert any("SHA-256 mismatch" in error for error in tampered["errors"])

        first_source.write_bytes(f"archive-0".encode())
        (root / "data/master/source_configurations.csv").write_text(
            "source_code,configuration_code\n"
            + "\n".join(line for line in link_rows[1:] if not line.startswith("current_0,")) + "\n",
            encoding="utf-8",
        )
        missing_link = validate_cennik_preflight(root)
        assert missing_link["status"] == "fail"
        assert any("no source-to-configuration links" in error for error in missing_link["errors"])


CI_EFFICIENCY_WORKFLOWS = (
    ".github/workflows/sandero-stepway-ecog120-automatic-reporting.yml",
    ".github/workflows/jogger-hybrid155-automatic-reporting.yml",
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


def _check_baseline_repair_contract(content: str) -> None:
    if not BASELINE_REPAIR_WORKFLOW.is_file():
        raise SystemExit("DKB Autonomous Engine contract failed: baseline-repair.yml is missing.")
    repair = BASELINE_REPAIR_WORKFLOW.read_text(encoding="utf-8")
    ae_required = (
        "checks: read",
        'const requiredBaselineChecks = [',
        '"Generated documentation / documentation-baseline --check"',
        '"Repository state / project-state --check"',
        'latest.status === "completed" && latest.conclusion === "failure"',
        'run.display_title === runName',
        'workflow_id: "baseline-repair.yml", ref: "main"',
        'pr_number: String(pr.number)',
        'expected_head_sha: headSha',
        'comparison.behind_by !== 0',
        'pr.base.sha !== mainSha',
    )
    event_driven_required = (
        "      - Repository Baselines",
        "      - completed",
        "github.event.workflow_run.conclusion == 'failure'",
        "github.event_name != 'workflow_run'",
    )
    repair_required = (
        'run-name: "Baseline Repair PR #${{ inputs.pr_number }} @ ${{ inputs.expected_head_sha }}"',
        "python tools/dkb.py project-state --apply",
        "python tools/dkb.py documentation-baseline --apply",
        "python tools/dkb.py project-state --check",
        "python tools/dkb.py documentation-baseline --check",
        'pr.head.sha !== expectedHead',
        'mainRef.object.sha !== expectedBase',
        "contents: write",
        "pull-requests: read",
        "git push origin",
        "CHANGELOG.md",
        "README.md",
        "project/ROADMAP.md",
        "project/SESSION_STATE.md",
        "project/state.json",
        "project/STATE_SUMMARY.md",
    )
    missing = [f"AE baseline recovery marker: {marker}" for marker in ae_required if marker not in content]
    missing.extend(
        f"AE event-driven baseline recovery marker: {marker}"
        for marker in event_driven_required if marker not in content
    )
    missing.extend(
        f"baseline repair safety marker: {marker}"
        for marker in repair_required if marker not in repair
    )
    if missing:
        raise SystemExit(
            "DKB Autonomous Engine baseline-recovery contract failed: "
            + "; ".join(missing)
        )


def _check_trusted_result_intake_contract() -> None:
    workflow = (ROOT / ".github" / "workflows" / "dkb-ae-trusted-result-intake.yml").read_text(encoding="utf-8")
    transport = (ROOT / "tools" / "dkb_ae_github_transport.py").read_text(encoding="utf-8")
    required_workflow = (
        '    - cron: "3 * * * *"',
        "  repository_dispatch:",
        "    types: [dkb_ae_result_pr_submitted]",
        "  workflow_dispatch:",
        "if: github.ref == 'refs/heads/main'",
        "          ref: main",
        "          persist-credentials: false",
        "  actions: read",
        "  contents: read",
        "  pull-requests: read",
    )
    missing = [marker for marker in required_workflow if marker not in workflow]
    if "pull_request_target:" in workflow or "pull_request:" in workflow:
        missing.append("intake must not run from pull-request event context")
    required_transport = (
        "def dispatch_trusted_intake(",
        'f"/repos/{REPOSITORY}/dispatches"',
        '"event_type": "dkb_ae_result_pr_submitted"',
        '"pull_request_number": pr_number',
        "intake_dispatch = dispatch_trusted_intake(token, task_id, pr.get(\"number\"), commit_sha)",
    )
    missing.extend(marker for marker in required_transport if marker not in transport)
    if missing:
        raise SystemExit("Trusted result-intake trigger contract failed: " + "; ".join(missing))

    try:
        import dkb_ae_github_transport as transport_module
    except ModuleNotFoundError:
        from tools import dkb_ae_github_transport as transport_module
    with patch.object(transport_module, "_request", return_value=b"") as request:
        dispatched = transport_module.dispatch_trusted_intake("test-token", "sample-task", 123, "a" * 40)
        assert dispatched == {"status": "dispatched"}
        request.assert_called_once()
        args, kwargs = request.call_args
        assert args == ("/repos/xbodzio7/Dacia-Knowledge-Base/dispatches", "test-token")
        assert kwargs["method"] == "POST"
        assert kwargs["payload"]["event_type"] == "dkb_ae_result_pr_submitted"
        assert kwargs["payload"]["client_payload"] == {
            "task_id": "sample-task", "pull_request_number": 123, "head_sha": "a" * 40,
        }
    with patch.object(transport_module, "_request", side_effect=transport_module.TransportError("dispatch unavailable")):
        failed = transport_module.dispatch_trusted_intake("test-token", "sample-task", 123, "a" * 40)
        assert failed["status"] == "failed"
        assert "dispatch unavailable" in failed["error"]


def check() -> None:
    _check_trusted_result_intake_contract()
    content = WORKFLOW.read_text(encoding="utf-8")
    producer_path = ROOT / ".github" / "workflows" / "dkb-ae-local-task-producer.yml"
    producer_content = producer_path.read_text(encoding="utf-8")
    producer_required = (
        "  workflow_dispatch:",
        "  push:",
        '      - ".github/workflows/dkb-ae-local-task-producer.yml"',
        '      - "tools/dkb_ae_task_producer.py"',
        '      - "data/source_intake/dkb_ae_local_task_registry.json"',
        '      - "data/source_intake/verified_input_bundle_receipts/**"',
    )
    missing_producer = [marker for marker in producer_required if marker not in producer_content]
    if "  schedule:" in producer_content:
        missing_producer.append("scheduled producer polling must remain disabled while registry changes are event-triggered")
    if missing_producer:
        raise SystemExit(
            "DKB AE task-producer trigger contract failed: " + "; ".join(missing_producer)
        )
    executor_content = EXECUTOR.read_text(encoding="utf-8") if EXECUTOR.is_file() else ""
    required = (
        'cron: "7,17,27,37,47,57 * * * *"',
        "workflow_dispatch:",
        "  push:",
        "      - main",
        '      - ".github/workflows/dkb-autonomous-engine.yml"',
        '      - "project/state.json"',
        '      - "tools/dkb_autonomous_engine_*.py"',
        "  actions: write",
        "  contents: write",
        "  pull-requests: write",
        "if: github.ref == 'refs/heads/main' && (github.event_name != 'workflow_run' || github.event.workflow_run.conclusion == 'failure')",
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
        "if: github.event_name != 'schedule'",
        'event: "workflow_dispatch"',
        "workflow_id: workflowId",
        "ref: pr.head.ref",
        "shell: bash",
        "set -o pipefail",
        '| tee -a "$GITHUB_STEP_SUMMARY"',
        '.addHeading("DKB Autonomous Engine — dispatch report")',
        '["Trigger", context.eventName]',
        '["Schedule", context.payload.schedule || "not scheduled"]',
        '["Commit", context.sha]',
        '["Open PRs scanned", String(pullRequests.length)]',
        'const required = [',
        '"Python 3.10"',
        '"Python 3.13"',
        '"Python 3.14"',
        '"Package workflow / Windows"',
        '"Generated documentation / documentation-baseline --check"',
        '"Repository state / project-state --check"',
        'github.rest.repos.compareCommitsWithBasehead(',
        'behind_by !== 0',
        'github.paginate(github.rest.checks.listForRef',
        'github.rest.pulls.merge(',
        'sha: headSha, merge_method: "squash"',
        'pr.mergeable_state !== "clean"',
    )
    forbidden = (
        "name: Dispatch the fixed Sandero render-only package when eligible",
        "name: Dispatch the fixed Sandero residual pages 8-10 package when eligible",
        "name: Dispatch the fixed Bigster cennik pages 2, 3, 7 and 8 analysis when eligible",
        "name: Dispatch the fixed Duster Mini residual render-only package when eligible",
        "sandero_brochure_visual_inventory_and_source_to_master_reconciliation_20261214_001",
        "duster_mini_brochure_residual_source_wide_inventory_20261215_001",
        "bigster_my26_20261102_pages_2_3_7_8_operation_receipt.json",
        "tools/sandero_residual_pages_render_only.py",
        "pull_request_target:",
        "github.rest.repos.updateBranchProtection(",
        '>> "$GITHUB_STEP_SUMMARY"',
    )
    if "if: github.event_name != 'schedule'" not in content:
        raise SystemExit("DKB Autonomous Engine contract failed: scheduled runs must not repeat the read-only cennik preflight.")
    missing = [marker for marker in required if marker not in content]
    executor_required = (
        "def preflight_spec(plan: dict[str, Any])",
        "latest_official_cennik_current_state_reconciliation_20261215_001",
        "official_cennik_current_state_reconciliation.py",
        "read_only_prerequisite_check",
        "preflight_success",
        "preflight_failed",
    )
    missing.extend(f"executor marker: {marker}" for marker in executor_required if marker not in executor_content)
    present = [marker for marker in forbidden if marker in content]
    if not PLANNER.is_file():
        missing.append("tools/dkb_autonomous_engine_planner.py")
    if not EXECUTOR.is_file():
        missing.append("tools/dkb_autonomous_engine_executor.py")
    if not CENNIK_PREFLIGHT.is_file():
        missing.append("tools/official_cennik_current_source_preflight.py")
    if not CENNIK_MASTER_AUDIT.is_file():
        missing.append("tools/official_cennik_current_master_contract_audit.py")
    if missing or present:
        details = []
        if missing:
            details.append("missing safety markers: " + ", ".join(missing))
        if present:
            details.append("forbidden capabilities found: " + ", ".join(present))
        raise SystemExit("DKB Autonomous Engine contract failed: " + "; ".join(details))
    _check_planner_contract()
    _check_executor_contract()
    _check_executor_report_completeness()
    _check_cennik_preflight_contract()
    _check_cennik_master_audit_contract()
    _check_ci_efficiency_contract()
    _check_baseline_repair_contract(content)


def main() -> int:
    parser = argparse.ArgumentParser(description="Check the DKB Autonomous Engine safety and planner contracts.")
    parser.add_argument("--check", action="store_true", help="run read-only contract checks")
    parser.parse_args()
    check()
    print("DKB Autonomous Engine workflow and planner contracts: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
