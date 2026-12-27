from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from tools.change_impact_matrix import (
    REQUIRED_AREAS,
    REQUIRED_TEST_CONTRACT_ITEMS,
    requires_matrix,
    validate_change_impact,
    validate_matrix_text,
)


def matrix_text(result: str = "PASS") -> str:
    rows = [
        "| Area | Required evidence | Result (PASS / FAIL / N/A) | Evidence (command: ... / artifact: ...) | Notes / unresolved items |",
        "|---|---|---|---|---|",
    ]
    for area in REQUIRED_AREAS:
        note = "Not applicable: no affected surface in this package" if result == "N/A" else "Observed: all focused assertions passed"
        rows.append(f"| {area} | required evidence | {result} | command: python -m unittest tests.test_change_impact_matrix | {note} |")
    return "\n".join([
        "# Change-impact matrix",
        "## Package identity",
        "- Package: test-package",
        "## Change inventory",
        "| Entity type | Exact IDs |",
        "## Change-impact matrix",
        *rows,
        "## Test-contract review",
        *[f"- [x] {item}" for item in REQUIRED_TEST_CONTRACT_ITEMS],
        "## Failure classification",
        "| Failure | Category |",
        "## Closure",
        "- Final tested head SHA: recorded in PR review",
    ])


class ChangeImpactMatrixTests(unittest.TestCase):
    def test_master_data_and_source_paths_require_matrix(self) -> None:
        self.assertTrue(requires_matrix("data/master/configurations.csv"))
        self.assertTrue(requires_matrix("data/master/sources.csv"))
        self.assertTrue(requires_matrix("data/source_intake/manifest.json"))
        self.assertFalse(requires_matrix("data/source_intake/dkb_ae_local_task_registry.json"))
        self.assertFalse(requires_matrix("data/source_intake/dacia_my26_prior_analysis_receipt_51999034361.json"))
        self.assertTrue(requires_matrix("data/imports/duster_price_list_20261102_items.csv"))
        self.assertTrue(requires_matrix("PDF/Cenniki/striker.pdf"))
        self.assertTrue(requires_matrix("owner_supplied/2026-11-02/3b4618d7da.pdf"))
        self.assertTrue(requires_matrix("data/reporting/striker_completeness.json"))
        self.assertFalse(requires_matrix("data/reporting/report_registry.json"))
        self.assertFalse(requires_matrix("project/ROADMAP.md"))

    def test_non_data_change_does_not_require_matrix(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            self.assertEqual(
                validate_change_impact(["tools/new_tool.py"], Path(temporary)),
                [],
            )

    def test_master_data_change_without_matrix_fails(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            errors = validate_change_impact(["data/master/configurations.csv"], Path(temporary))
        self.assertTrue(any("require exactly one added or updated" in error for error in errors))

    def test_complete_matrix_passes_for_master_data_change(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            matrix = root / "project/packages/CHANGE_IMPACT_MATRIX_test.md"
            matrix.parent.mkdir(parents=True)
            matrix.write_text(matrix_text(), encoding="utf-8")
            self.assertEqual(
                validate_change_impact(
                    ["data/master/configurations.csv", "project/packages/CHANGE_IMPACT_MATRIX_test.md"],
                    root,
                ),
                [],
            )

    def test_pass_requires_an_explicit_observed_outcome(self) -> None:
        generic = matrix_text().replace(
            "Observed: all focused assertions passed",
            "Verified against candidate tree",
        )
        errors = validate_matrix_text(generic)
        self.assertTrue(any(
            "PASS requires an observed outcome" in error
            for error in errors
        ))

        empty = matrix_text().replace(
            "Observed: all focused assertions passed",
            "Observed:",
        )
        errors = validate_matrix_text(empty)
        self.assertTrue(any(
            "PASS observed outcome must not be empty" in error
            for error in errors
        ))

    def test_missing_area_and_missing_evidence_fail(self) -> None:
        content = matrix_text().replace(
            "| Portfolio summaries | required evidence | PASS | command: python -m unittest tests.test_change_impact_matrix | Observed: all focused assertions passed |\n",
            "",
        ).replace(
            "command: python -m unittest tests.test_change_impact_matrix",
            "",
            1,
        )
        errors = validate_matrix_text(content)
        self.assertTrue(any("missing required area: Portfolio summaries" in error for error in errors))
        self.assertTrue(any("evidence must use" in error for error in errors))

    def test_failed_or_unjustified_not_applicable_rows_fail(self) -> None:
        content = matrix_text().replace(
            "| Tooling | required evidence | PASS | command: python -m unittest tests.test_change_impact_matrix | Observed: all focused assertions passed |",
            "| Tooling | required evidence | FAIL | command: python -m unittest tests.test_change_impact_matrix | Failure unresolved |",
        ).replace(
            "| CI | required evidence | PASS | command: python -m unittest tests.test_change_impact_matrix | Observed: all focused assertions passed |",
            "| CI | required evidence | N/A | command: python -m unittest tests.test_change_impact_matrix | |",
        )
        errors = validate_matrix_text(content)
        self.assertTrue(any("Tooling: result must be PASS or justified N/A" in error for error in errors))
        self.assertTrue(any("CI: N/A requires a reason" in error for error in errors))

        unchecked = matrix_text().replace(f"- [x] {REQUIRED_TEST_CONTRACT_ITEMS[4]}", f"- [ ] {REQUIRED_TEST_CONTRACT_ITEMS[4]}")
        self.assertTrue(any(
            "ten exact template items" in error
            for error in validate_matrix_text(unchecked)
        ))
        duplicate = matrix_text() + "\n| CI | required evidence | PASS | tests/quality.log | Duplicate row |"
        self.assertTrue(any(
            "CI: duplicate matrix row" in error
            for error in validate_matrix_text(duplicate)
        ))

    def test_checklist_must_match_the_exact_template_items(self) -> None:
        content = matrix_text().replace(
            f"- [x] {REQUIRED_TEST_CONTRACT_ITEMS[0]}",
            "- [x] an unrelated but checked statement",
        )
        self.assertTrue(any(
            "ten exact template items" in error
            for error in validate_matrix_text(content)
        ))

    def test_artifact_evidence_must_exist_and_stay_inside_repository(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            matrix = root / "project/packages/CHANGE_IMPACT_MATRIX_test.md"
            matrix.parent.mkdir(parents=True)
            content = matrix_text().replace(
                "command: python -m unittest tests.test_change_impact_matrix",
                "artifact: reports/quality.log",
            )
            matrix.write_text(content, encoding="utf-8")
            errors = validate_change_impact(
                ["data/master/configurations.csv", "project/packages/CHANGE_IMPACT_MATRIX_test.md"],
                root,
            )
            self.assertTrue(any(
                "referenced evidence artifact does not exist" in error
                for error in errors
            ))
            (root / "reports").mkdir()
            (root / "reports/quality.log").write_text("PASS\\n", encoding="utf-8")
            self.assertEqual(
                validate_change_impact(
                    ["data/master/configurations.csv", "project/packages/CHANGE_IMPACT_MATRIX_test.md"],
                    root,
                ),
                [],
            )


if __name__ == "__main__":
    unittest.main()
