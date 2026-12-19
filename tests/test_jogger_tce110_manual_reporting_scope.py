from __future__ import annotations

import sys
import unittest
from collections import Counter
from pathlib import Path

REPOSITORY = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPOSITORY / "tools"))

import configuration_completeness as completeness
import configuration_comparison as comparison
import source_coverage

AS_OF = "2026-07-03"
SPEC = REPOSITORY / "data/reporting/jogger_tce110_manual_completeness.json"
EVIDENCE = REPOSITORY / "data/reporting/jogger_tce110_manual_gap_evidence.spec"
CONFIGURATIONS = {
    "jogger_expression_5seat_tce110_manual",
    "jogger_expression_7seat_tce110_manual",
    "jogger_extreme_5seat_tce110_manual",
    "jogger_extreme_7seat_tce110_manual",
    "jogger_journey_5seat_tce110_manual",
    "jogger_journey_7seat_tce110_manual",
}

class JoggerTce110ManualReportingScopeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.completeness = completeness.collect_report(REPOSITORY, SPEC, AS_OF)
        cls.coverage = source_coverage.collect_report(REPOSITORY, SPEC, AS_OF)
        cls.comparison = comparison.collect_report(REPOSITORY, SPEC, EVIDENCE, AS_OF)

    def test_scope_selects_exactly_six_configurations_and_denominators(self) -> None:
        scope = self.completeness["scope"]
        self.assertEqual(set(scope["reporting_configuration_codes"]), CONFIGURATIONS)
        self.assertEqual(scope["reporting_configurations"], 6)
        self.assertEqual(scope["technical_slots"], 51)
        self.assertEqual(scope["equipment_attributes"], 59)
        self.assertEqual(scope["sources"], 1)

    def test_completeness_is_exact_and_gap_free(self) -> None:
        self.assertEqual(self.completeness["technical"], {"applicable": 303, "coverage_percent": "100.00", "denominator": 306, "missing": 0, "not_applicable": 3, "present": 303})
        equipment = self.completeness["equipment"]
        self.assertEqual(equipment["applicable"], equipment["denominator"])
        self.assertEqual(equipment["coverage_percent"], "100.00")
        self.assertEqual(equipment["missing"], 0)
        self.assertEqual(equipment["not_applicable"], 0)
        self.assertEqual(
            equipment["standard"] + equipment["optional"]
            + equipment["not_available"] + equipment["unknown"],
            equipment["recorded"],
        )
        self.assertEqual(self.completeness["gaps"], {"equipment": [], "technical": []})

    def test_source_coverage_is_complete_for_technical_equipment_and_prices(self) -> None:
        self.assertEqual(self.coverage["source_registration"], {"expected": 1, "future": 0, "inactive": 0, "metadata_complete": 1, "missing": 0, "registered": 1})
        self.assertEqual(self.coverage["areas"], {"covered": 24, "denominator": 24, "missing": 0, "partial": 0, "source_missing": 0})
        self.assertEqual(self.coverage["sections"], {"covered": 210, "denominator": 210, "missing": 0, "not_applicable": 0, "partial": 0, "source_missing": 0})
        technical = self.coverage["records"]["technical"]
        self.assertEqual(
            technical["present"] + technical["missing"],
            technical["expected"],
        )
        technical_gaps = [
            gap for gap in self.coverage["gaps"]
            if gap.get("area") == "technical"
        ]
        equipment_gaps = [
            gap for gap in self.coverage["gaps"]
            if gap.get("area") == "equipment"
        ]
        self.assertEqual(technical["missing"], len(technical_gaps))
        self.assertEqual(self.coverage["records"]["equipment"]["missing"], len(equipment_gaps))
        self.assertEqual(self.coverage["records"]["prices"]["missing"], 0)

    def test_fifteen_pairs_have_expected_types_and_are_comparable(self) -> None:
        pairs = self.comparison["pairs"]
        self.assertEqual(len(pairs), 15)
        self.assertEqual(Counter(pair["pair_type"] for pair in pairs), Counter({"different_version_same_transmission": 12, "same_version_same_transmission": 3}))
        for pair in pairs:
            for domain in ("prices", "technical", "equipment"):
                non_comparable = [
                    item for item in pair[domain]
                    if item["comparison"] == "not_comparable"
                ]
                self.assertEqual(
                    len(non_comparable),
                    pair["summary"][domain]["not_comparable"],
                )

    def test_comparison_summary_is_stable(self) -> None:
        summary = self.comparison["summary"]
        for domain in ("prices", "technical", "equipment"):
            result = summary[domain]
            self.assertEqual(
                result["comparisons"],
                result["equal"] + result["different"] + result["not_comparable"],
            )
        self.assertEqual(
            summary["total_differences"],
            sum(summary[domain]["different"] for domain in ("prices", "technical", "equipment")),
        )

    def test_all_seventy_five_range_comparisons_preserve_interval_semantics(self) -> None:
        ranged = [item for pair in self.comparison["pairs"] for item in pair["technical"] if "minimum_value" in item["left"] or "minimum_value" in item["right"]]
        self.assertEqual(len(ranged), 75)
        self.assertEqual(Counter(item["comparison"] for item in ranged), Counter({"equal": 66, "different": 9}))
        self.assertEqual(Counter(item.get("range_relation") for item in ranged), Counter({"identical": 66, "disjoint": 9}))
        for item in ranged:
            for side in ("left", "right"):
                self.assertIn("minimum_value", item[side])
                self.assertIn("maximum_value", item[side])
                self.assertNotIn("normalized_value", item[side])

    def test_empty_gap_evidence_remains_valid_and_all_prices_differ(self) -> None:
        self.assertEqual(self.comparison["evidence_summary"], {"total": 0, "ambiguous": 0, "found": 0, "not_stated": 0, "out_of_scope": 0})
        self.assertEqual(self.comparison["summary"]["prices"], {"comparisons": 15, "equal": 0, "different": 15, "not_comparable": 0})

if __name__ == "__main__":
    unittest.main()
