from __future__ import annotations

import sys
import unittest
from pathlib import Path

REPOSITORY = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPOSITORY / "tools"))

import configuration_completeness as completeness  # noqa: E402
import configuration_comparison as comparison  # noqa: E402
import source_coverage  # noqa: E402

AS_OF = "2026-12-08"
SPEC = REPOSITORY / "data/reporting/jogger_expression_ecog120_automatic_completeness.json"
EVIDENCE = REPOSITORY / "data/reporting/jogger_ecog120_automatic_gap_evidence.spec"
CONFIGURATIONS = {
    "jogger_expression_5seat_ecog120_automatic",
    "jogger_expression_7seat_ecog120_automatic",
}


class JoggerExpressionEcoG120AutomaticReportingScopeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.completeness = completeness.collect_report(REPOSITORY, SPEC, AS_OF)
        cls.coverage = source_coverage.collect_report(REPOSITORY, SPEC, AS_OF)
        cls.comparison = comparison.collect_report(REPOSITORY, SPEC, EVIDENCE, AS_OF)

    def test_scope_is_exact_and_source_bounded(self) -> None:
        scope = self.completeness["scope"]
        self.assertEqual(set(scope["reporting_configuration_codes"]), CONFIGURATIONS)
        self.assertEqual(scope["reporting_configurations"], 2)
        self.assertEqual(scope["technical_slots"], 48)
        self.assertEqual(scope["equipment_attributes"], 7)
        self.assertEqual(scope["sources"], 1)

    def test_technical_and_equipment_coverage_has_only_declared_not_applicable_slots(self) -> None:
        self.assertEqual(
            self.completeness["technical"],
            {
                "applicable": 95,
                "coverage_percent": "100.00",
                "denominator": 96,
                "missing": 0,
                "not_applicable": 1,
                "present": 95,
            },
        )
        self.assertEqual(
            self.completeness["equipment"]["denominator"], 14
        )
        self.assertEqual(self.completeness["equipment"]["applicable"], 13)
        self.assertEqual(self.completeness["equipment"]["not_applicable"], 1)
        self.assertEqual(self.completeness["equipment"]["missing"], 0)
        self.assertEqual(self.completeness["gaps"], {"equipment": [], "technical": []})

    def test_source_coverage_is_complete_for_the_scoped_current_cennik_batch(self) -> None:
        self.assertEqual(self.coverage["source_registration"]["missing"], 0)
        self.assertEqual(self.coverage["areas"]["missing"], 0)
        self.assertEqual(self.coverage["sections"]["missing"], 0)
        self.assertEqual(self.coverage["records"]["technical"]["present"], 95)
        self.assertEqual(self.coverage["records"]["equipment"]["present"], 13)
        self.assertEqual(self.coverage["records"]["prices"]["present"], 2)
        self.assertEqual(self.coverage["gaps"], [])

    def test_five_and_seven_seat_configurations_compare_without_price_gaps(self) -> None:
        self.assertEqual(len(self.comparison["pairs"]), 1)
        pair = self.comparison["pairs"][0]
        self.assertEqual(pair["pair_type"], "same_version_same_transmission")
        self.assertEqual(pair["summary"]["prices"]["different"], 1)
        self.assertEqual(self.comparison["evidence_summary"]["total"], 0)


if __name__ == "__main__":
    unittest.main()
