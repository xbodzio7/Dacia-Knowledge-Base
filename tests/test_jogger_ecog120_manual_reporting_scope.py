from __future__ import annotations

import sys
import unittest
from collections import Counter
from pathlib import Path

REPOSITORY = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPOSITORY / "tools"))

import configuration_completeness as completeness  # noqa: E402
import configuration_comparison as comparison  # noqa: E402
import source_coverage  # noqa: E402

AS_OF = "2026-12-08"
SPEC = REPOSITORY / "data/reporting/jogger_ecog120_manual_completeness.json"
EVIDENCE = REPOSITORY / "data/reporting/jogger_ecog120_manual_gap_evidence.spec"
CONFIGURATIONS = {
    "jogger_essential_5seat_ecog120_manual",
    "jogger_expression_5seat_ecog120_manual",
    "jogger_expression_7seat_ecog120_manual",
    "jogger_extreme_5seat_ecog120_manual",
    "jogger_extreme_7seat_ecog120_manual",
}


class JoggerEcoG120ManualReportingScopeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.completeness = completeness.collect_report(REPOSITORY, SPEC, AS_OF)
        cls.coverage = source_coverage.collect_report(REPOSITORY, SPEC, AS_OF)
        cls.comparison = comparison.collect_report(REPOSITORY, SPEC, EVIDENCE, AS_OF)

    def test_scope_matches_current_five_configuration_catalogue(self) -> None:
        scope = self.completeness["scope"]
        self.assertEqual(set(scope["reporting_configuration_codes"]), CONFIGURATIONS)
        self.assertEqual(scope["reporting_configurations"], 5)
        self.assertEqual(scope["technical_slots"], 93)
        self.assertEqual(scope["equipment_attributes"], 60)
        self.assertEqual(scope["sources"], 1)

    def test_completeness_preserves_eleven_unresolved_technical_slots_with_explicit_seat_applicability(self) -> None:
        self.assertEqual(self.completeness["technical"], {
            "applicable": 462, "coverage_percent": "97.62", "denominator": 465,
            "missing": 11, "not_applicable": 3, "present": 451,
        })
        self.assertEqual(self.completeness["equipment"], {
            "applicable": 297, "coverage_percent": "100.00", "denominator": 300,
            "missing": 0, "not_applicable": 3, "not_available": 50,
            "optional": 27, "recorded": 297, "standard": 217, "unknown": 3,
        })
        self.assertEqual(self.completeness["gaps"]["equipment"], [])
        self.assertEqual(len(self.completeness["gaps"]["technical"]), 11)

    def test_source_coverage_exposes_the_eleven_unresolved_manual_slots(self) -> None:
        self.assertEqual(self.coverage["source_registration"]["missing"], 0)
        areas = self.coverage["areas"]
        self.assertEqual(
            areas["covered"] + areas["partial"] + areas["missing"] + areas["source_missing"],
            areas["denominator"],
        )
        self.assertEqual(areas["source_missing"], 0)
        sections = self.coverage["sections"]
        self.assertEqual(
            sections["covered"] + sections["partial"] + sections["missing"]
            + sections["not_applicable"] + sections["source_missing"],
            sections["denominator"],
        )
        self.assertEqual(sections["source_missing"], 0)
        for area in ("technical", "equipment", "prices"):
            records = self.coverage["records"][area]
            self.assertEqual(records["present"] + records["missing"], records["expected"])
            self.assertEqual(records["missing"], 11 if area == "technical" else 0)
        expected = {
            ("jogger_essential_5seat_ecog120_manual", "infotainment_screen_size"),
            ("jogger_expression_5seat_ecog120_manual", "centre_console_variant"),
            ("jogger_expression_5seat_ecog120_manual", "steering_wheel_material"),
            ("jogger_expression_7seat_ecog120_manual", "centre_console_variant"),
            ("jogger_expression_7seat_ecog120_manual", "steering_wheel_material"),
            ("jogger_extreme_5seat_ecog120_manual", "centre_console_variant"),
            ("jogger_extreme_5seat_ecog120_manual", "key_count"),
            ("jogger_extreme_5seat_ecog120_manual", "steering_wheel_material"),
            ("jogger_extreme_7seat_ecog120_manual", "centre_console_variant"),
            ("jogger_extreme_7seat_ecog120_manual", "key_count"),
            ("jogger_extreme_7seat_ecog120_manual", "steering_wheel_material"),
        }
        self.assertEqual(
            {(gap["configuration_code"], gap["attribute_code"]) for gap in self.coverage["gaps"]},
            expected,
        )
        self.assertTrue(all(gap["area"] == "technical" and gap["state"] == "record_missing" for gap in self.coverage["gaps"]))

    def test_comparisons_cover_all_ten_pairs(self) -> None:
        pairs = self.comparison["pairs"]
        self.assertEqual(len(pairs), 10)
        self.assertEqual(Counter(pair["pair_type"] for pair in pairs), Counter({
            "different_version_same_transmission": 8, "same_version_same_transmission": 2,
        }))
        self.assertEqual(sum(pair["summary"]["prices"]["different"] for pair in pairs), 10)
        for pair in pairs:
            non_comparable = [
                item for item in pair["equipment"]
                if item["comparison"] == "not_comparable"
            ]
            self.assertEqual(
                len(non_comparable),
                pair["summary"]["equipment"]["not_comparable"],
            )

    def test_range_comparisons_preserve_interval_semantics(self) -> None:
        ranged = [
            item for pair in self.comparison["pairs"] for item in pair["technical"]
            if "minimum_value" in item["left"] or "minimum_value" in item["right"]
        ]
        self.assertTrue(ranged)
        self.assertTrue(all(item.get("range_relation") in {"identical", "overlapping", "disjoint"} for item in ranged))
        for item in ranged:
            for side in ("left", "right"):
                self.assertIn("minimum_value", item[side])
                self.assertIn("maximum_value", item[side])
                self.assertNotIn("normalized_value", item[side])

    def test_unfilled_technical_slots_remain_explicitly_unresolved(self) -> None:
        self.assertEqual(self.comparison["evidence_summary"], {
            "total": 11, "ambiguous": 11, "found": 0, "not_stated": 0, "out_of_scope": 0,
        })


if __name__ == "__main__":
    unittest.main()
