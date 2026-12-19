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
SPEC = REPOSITORY / "data/reporting/jogger_hybrid155_automatic_completeness.json"
EVIDENCE = REPOSITORY / "data/reporting/jogger_hybrid155_automatic_gap_evidence.spec"
CONFIGURATIONS = {
    "jogger_expression_5seat_hybrid155_automatic",
    "jogger_expression_7seat_hybrid155_automatic",
    "jogger_extreme_5seat_hybrid155_automatic",
    "jogger_extreme_7seat_hybrid155_automatic",
}


class JoggerHybrid155AutomaticReportingScopeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.completeness = completeness.collect_report(REPOSITORY, SPEC, AS_OF)
        cls.coverage = source_coverage.collect_report(REPOSITORY, SPEC, AS_OF)
        cls.comparison = comparison.collect_report(REPOSITORY, SPEC, EVIDENCE, AS_OF)

    def test_scope_matches_current_four_configuration_catalogue(self) -> None:
        scope = self.completeness["scope"]
        self.assertEqual(set(scope["reporting_configuration_codes"]), CONFIGURATIONS)
        self.assertEqual(scope["reporting_configurations"], 4)
        self.assertEqual(scope["technical_slots"], 92)
        self.assertEqual(scope["equipment_attributes"], 60)
        self.assertEqual(scope["sources"], 1)

    def test_completeness_exposes_two_unresolved_key_count_gaps(self) -> None:
        self.assertEqual(self.completeness["technical"], {
            "applicable": 366, "coverage_percent": "99.45", "denominator": 368,
            "missing": 2, "not_applicable": 2, "present": 364,
        })
        self.assertEqual(self.completeness["equipment"], {
            "applicable": 238, "coverage_percent": "100.00", "denominator": 240,
            "missing": 0, "not_applicable": 2, "not_available": 27,
            "optional": 24, "recorded": 238, "standard": 185, "unknown": 2,
        })
        self.assertEqual(self.completeness["gaps"]["equipment"], [])
        self.assertEqual(
            {
                (row["configuration_code"], row["attribute_code"])
                for row in self.completeness["gaps"]["technical"]
            },
            {
                ("jogger_extreme_5seat_hybrid155_automatic", "key_count"),
                ("jogger_extreme_7seat_hybrid155_automatic", "key_count"),
            },
        )

    def test_source_coverage_exposes_the_two_unresolved_key_count_slots(self) -> None:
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
            self.assertEqual(records["missing"], 2 if area == "technical" else 0)
        self.assertEqual(
            {(gap["configuration_code"], gap["attribute_code"]) for gap in self.coverage["gaps"]},
            {
                ("jogger_extreme_5seat_hybrid155_automatic", "key_count"),
                ("jogger_extreme_7seat_hybrid155_automatic", "key_count"),
            },
        )
        self.assertTrue(all(gap["area"] == "technical" and gap["state"] == "record_missing" for gap in self.coverage["gaps"]))

    def test_six_pairs_have_expected_types(self) -> None:
        pairs = self.comparison["pairs"]
        self.assertEqual(len(pairs), 6)
        self.assertEqual(Counter(pair["pair_type"] for pair in pairs), Counter({
            "different_version_same_transmission": 4, "same_version_same_transmission": 2,
        }))
        self.assertEqual(sum(pair["summary"]["prices"]["different"] for pair in pairs), 6)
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

    def test_unresolved_key_count_evidence_is_explicit(self) -> None:
        self.assertEqual(self.comparison["evidence_summary"], {
            "total": 2, "ambiguous": 2, "found": 0, "not_stated": 0, "out_of_scope": 0,
        })


if __name__ == "__main__":
    unittest.main()
