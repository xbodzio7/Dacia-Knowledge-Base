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
SPEC = REPOSITORY / "data/reporting/jogger_ecog120_automatic_completeness.json"
EVIDENCE = REPOSITORY / "data/reporting/jogger_ecog120_automatic_gap_evidence.spec"
CONFIGURATIONS = {
    "jogger_extreme_5seat_ecog120_automatic",
    "jogger_extreme_7seat_ecog120_automatic",
}


class JoggerEcoG120AutomaticReportingScopeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.completeness = completeness.collect_report(REPOSITORY, SPEC, AS_OF)
        cls.coverage = source_coverage.collect_report(REPOSITORY, SPEC, AS_OF)
        cls.comparison = comparison.collect_report(REPOSITORY, SPEC, EVIDENCE, AS_OF)

    def test_scope_selects_current_extreme_configurations(self) -> None:
        scope = self.completeness["scope"]
        self.assertEqual(set(scope["reporting_configuration_codes"]), CONFIGURATIONS)
        self.assertEqual(scope["reporting_configurations"], 2)
        self.assertEqual(scope["technical_slots"], 91)
        self.assertEqual(scope["equipment_attributes"], 60)
        self.assertEqual(scope["sources"], 1)

    def test_completeness_is_gap_free(self) -> None:
        self.assertEqual(self.completeness["technical"], {
            "applicable": 181, "coverage_percent": "100.00", "denominator": 182,
            "missing": 0, "not_applicable": 1, "present": 181,
        })
        self.assertEqual(self.completeness["equipment"], {
            "applicable": 119, "coverage_percent": "100.00", "denominator": 120,
            "missing": 0, "not_applicable": 1, "not_available": 6,
            "optional": 14, "recorded": 119, "standard": 99, "unknown": 0,
        })
        self.assertEqual(self.completeness["gaps"], {"equipment": [], "technical": []})

    def test_source_coverage_is_complete(self) -> None:
        self.assertEqual(self.coverage["source_registration"]["missing"], 0)
        self.assertEqual(self.coverage["areas"], {
            "covered": 8, "denominator": 8, "missing": 0, "partial": 0, "source_missing": 0,
        })
        sections = self.coverage["sections"]
        self.assertEqual(sections["covered"], sections["denominator"])
        self.assertEqual(sections["missing"], 0)
        self.assertEqual(sections["not_applicable"], 0)
        self.assertEqual(sections["partial"], 0)
        self.assertEqual(sections["source_missing"], 0)
        technical = self.coverage["records"]["technical"]
        self.assertGreaterEqual(technical["present"], technical["expected"])
        self.assertEqual(technical["missing"], 0)
        self.assertEqual(self.coverage["records"]["equipment"]["present"], 119)
        self.assertEqual(self.coverage["records"]["prices"]["present"], 2)
        self.assertEqual(self.coverage["gaps"], [])

    def test_five_and_seven_seat_pair_is_comparable(self) -> None:
        self.assertEqual(len(self.comparison["pairs"]), 1)
        pair = self.comparison["pairs"][0]
        self.assertEqual(pair["pair_type"], "same_version_same_transmission")
        self.assertEqual(pair["summary"]["prices"]["different"], 1)
        not_comparable = [
            item for item in pair["equipment"]
            if item["comparison"] == "not_comparable"
        ]
        self.assertEqual(
            len(not_comparable),
            pair["summary"]["equipment"]["not_comparable"],
        )
        self.assertTrue(
            all(
                item["left"].get("state") != "recorded"
                or item["right"].get("state") != "recorded"
                for item in not_comparable
            )
        )
        self.assertEqual(self.comparison["evidence_summary"]["total"], 0)


if __name__ == "__main__":
    unittest.main()
