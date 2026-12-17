from __future__ import annotations

import sys
import unittest
from collections import Counter
from pathlib import Path

REPOSITORY = Path(__file__).resolve().parents[1]
TOOLS = REPOSITORY / "tools"
sys.path.insert(0, str(TOOLS))

import configuration_completeness as completeness  # noqa: E402
import configuration_comparison as comparison  # noqa: E402
import source_coverage  # noqa: E402

AS_OF = "2026-02-06"
SCOPES = {
    "ecog100": {
        "spec": REPOSITORY / "data" / "reporting" / "duster_ecog100_completeness.json",
        "evidence": REPOSITORY / "data" / "reporting" / "duster_ecog100_gap_evidence.spec",
        "configurations": {
            "duster_iii_essential_ecog100_4x2_manual",
            "duster_iii_expression_ecog100_4x2_manual",
            "duster_iii_extreme_ecog100_4x2_manual",
            "duster_iii_journey_ecog100_4x2_manual",
        },
        "technical_slots": 21,
        "technical_records": 84,
        "technical_comparisons": 126,
        "equipment_records": 232,
        "pair_count": 6,
        "equal_prices": 1,
        "different_prices": 5,
        "equipment_differences": 81,
        "total_differences": 86,
    },
    "ecog120": {
        "spec": REPOSITORY / "data" / "reporting" / "historical" / "duster_ecog120_completeness_20260206.json",
        "evidence": REPOSITORY / "data" / "reporting" / "historical" / "duster_ecog120_gap_evidence_20260206.spec",
        "configurations": {
            "duster_iii_essential_ecog120_4x2_manual",
            "duster_iii_expression_ecog120_4x2_manual",
            "duster_iii_extreme_ecog120_4x2_manual",
            "duster_iii_journey_ecog120_4x2_manual",
        },
        "technical_slots": 43,
        "technical_records": 172,
        "technical_present": 171,
        "technical_missing": 1,
        "technical_coverage_percent": "99.42",
        "technical_comparisons": 276,
        "technical_differences": 2,
        "technical_not_comparable": 3,
        "equipment_records": 232,
        "pair_count": 6,
        "equal_prices": 0,
        "different_prices": 6,
        "equipment_differences": 81,
        "total_differences": 89,
    },
    "hybrid140": {
        "spec": REPOSITORY / "data" / "reporting" / "duster_hybrid140_completeness.json",
        "evidence": REPOSITORY / "data" / "reporting" / "duster_hybrid140_gap_evidence.spec",
        "configurations": {
            "duster_iii_expression_hybrid140_4x2_automatic",
            "duster_iii_extreme_hybrid140_4x2_automatic",
            "duster_iii_journey_hybrid140_4x2_automatic",
            "duster_iii_journey_plus_hybrid140_4x2_automatic",
        },
        "technical_slots": 15,
        "technical_records": 60,
        "technical_comparisons": 90,
        "equipment_records": 232,
        "pair_count": 6,
        "equal_prices": 0,
        "different_prices": 6,
        "equipment_differences": 56,
        "total_differences": 62,
    },
    "hybrid155": {
        "spec": REPOSITORY / "data" / "reporting" / "duster_hybrid155_completeness.json",
        "evidence": REPOSITORY / "data" / "reporting" / "duster_hybrid155_gap_evidence.spec",
        "configurations": {
            "duster_iii_expression_hybrid155_4x2_automatic",
            "duster_iii_extreme_hybrid155_4x2_automatic",
            "duster_iii_journey_hybrid155_4x2_automatic",
        },
        "technical_slots": 37,
        "technical_records": 111,
        "technical_comparisons": 132,
        "technical_differences": 2,
        "equipment_records": 174,
        "pair_count": 3,
        "equal_prices": 0,
        "different_prices": 3,
        "equipment_differences": 28,
        "total_differences": 33,
    },
    "mildhybrid130_4x2": {
        "spec": REPOSITORY / "data" / "reporting" / "duster_mildhybrid130_4x2_completeness.json",
        "evidence": REPOSITORY / "data" / "reporting" / "duster_mildhybrid130_4x2_gap_evidence.spec",
        "configurations": {
            "duster_iii_expression_mildhybrid130_4x2_manual",
            "duster_iii_extreme_mildhybrid130_4x2_manual",
            "duster_iii_journey_mildhybrid130_4x2_manual",
        },
        "technical_slots": 15,
        "technical_records": 45,
        "technical_comparisons": 45,
        "equipment_records": 174,
        "pair_count": 3,
        "equal_prices": 0,
        "different_prices": 3,
        "equipment_differences": 28,
        "total_differences": 31,
    },
    "mildhybrid130_4x4": {
        "spec": REPOSITORY / "data" / "reporting" / "duster_mildhybrid130_4x4_completeness.json",
        "evidence": REPOSITORY / "data" / "reporting" / "duster_mildhybrid130_4x4_gap_evidence.spec",
        "configurations": {
            "duster_iii_expression_mildhybrid130_4x4_manual",
            "duster_iii_extreme_mildhybrid130_4x4_manual",
            "duster_iii_journey_mildhybrid130_4x4_manual",
        },
        "technical_slots": 17,
        "technical_records": 51,
        "technical_comparisons": 51,
        "technical_differences": 2,
        "equipment_records": 174,
        "pair_count": 3,
        "equal_prices": 1,
        "different_prices": 2,
        "equipment_differences": 28,
        "total_differences": 32,
    },
    "mildhybrid140_4x2": {
        "spec": REPOSITORY / "data" / "reporting" / "duster_mildhybrid140_4x2_completeness.json",
        "evidence": REPOSITORY / "data" / "reporting" / "duster_mildhybrid140_4x2_gap_evidence.spec",
        "configurations": {
            "duster_iii_expression_mildhybrid140_4x2_manual",
            "duster_iii_extreme_mildhybrid140_4x2_manual",
            "duster_iii_journey_mildhybrid140_4x2_manual",
        },
        "technical_slots": 40,
        "technical_records": 120,
        "technical_comparisons": 141,
        "technical_differences": 2,
        "equipment_records": 174,
        "pair_count": 3,
        "equal_prices": 0,
        "different_prices": 3,
        "equipment_differences": 28,
        "total_differences": 33,
    },
}


class DusterReportingScopeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.completeness = {
            name: completeness.collect_report(REPOSITORY, scope["spec"], AS_OF)
            for name, scope in SCOPES.items()
        }
        cls.coverage = {
            name: source_coverage.collect_report(REPOSITORY, scope["spec"], AS_OF)
            for name, scope in SCOPES.items()
        }
        cls.comparison = {
            name: comparison.collect_report(
                REPOSITORY,
                scope["spec"],
                scope["evidence"],
                AS_OF,
            )
            for name, scope in SCOPES.items()
        }

    def test_scopes_select_expected_current_configurations(self) -> None:
        for name, scope in SCOPES.items():
            report = self.completeness[name]
            self.assertEqual(
                set(report["scope"]["reporting_configuration_codes"]),
                scope["configurations"],
                name,
            )
            self.assertEqual(
                report["scope"]["reporting_configurations"],
                len(scope["configurations"]),
                name,
            )
            self.assertEqual(report["scope"]["sources"], 1, name)

    def test_scopes_have_expected_technical_slots_and_fifty_eight_equipment_attributes(self) -> None:
        for name, scope in SCOPES.items():
            report = self.completeness[name]
            self.assertEqual(report["scope"]["technical_slots"], scope["technical_slots"], name)
            self.assertEqual(report["scope"]["equipment_attributes"], 58, name)

    def test_completeness_is_one_hundred_percent(self) -> None:
        for name, scope in SCOPES.items():
            expected = scope["technical_records"]
            present = scope.get("technical_present", expected)
            missing = scope.get("technical_missing", 0)
            coverage = scope.get("technical_coverage_percent", "100.00")
            report = self.completeness[name]
            self.assertEqual(
                report["technical"],
                {
                    "applicable": expected,
                    "coverage_percent": coverage,
                    "denominator": expected,
                    "missing": missing,
                    "not_applicable": 0,
                    "present": present,
                },
                name,
            )
            self.assertEqual(report["equipment"]["coverage_percent"], "100.00", name)
            self.assertEqual(report["equipment"]["recorded"], scope["equipment_records"], name)
            if name == "ecog120":
                self.assertEqual(report["gaps"]["equipment"], [], name)
                self.assertEqual(len(report["gaps"]["technical"]), 1, name)
                self.assertIn("speaker_count", str(report["gaps"]["technical"]), name)
                self.assertIn("duster_iii_essential_ecog120_4x2_manual", str(report["gaps"]["technical"]), name)
            else:
                self.assertEqual(report["gaps"], {"equipment": [], "technical": []}, name)

    def test_source_coverage_is_complete(self) -> None:
        for name, report in self.coverage.items():
            self.assertEqual(
                report["source_registration"],
                {
                    "expected": 1,
                    "future": 0,
                    "inactive": 0,
                    "metadata_complete": 1,
                    "missing": 0,
                    "registered": 1,
                },
                name,
            )
            self.assertEqual(report["areas"]["missing"], 0, name)
            expected_missing_sections = 1 if name == "ecog120" else 0
            self.assertEqual(
                report["sections"]["missing"], expected_missing_sections, name
            )
            if name == "ecog120":
                self.assertEqual(
                    report["gaps"],
                    [
                        {
                            "source_code": "src_pl_duster_price_my26_py25_20260206",
                            "configuration_code": "duster_iii_essential_ecog120_4x2_manual",
                            "area": "technical",
                            "section": "Infotainment",
                            "attribute_code": "speaker_count",
                            "fuel_type_code": "",
                            "state": "record_missing",
                        }
                    ],
                    name,
                )
            else:
                self.assertEqual(report["gaps"], [], name)

    def test_comparisons_have_expected_complete_pairs(self) -> None:
        for name, scope in SCOPES.items():
            report = self.comparison[name]
            pair_count = scope["pair_count"]
            self.assertEqual(len(report["pairs"]), pair_count, name)
            self.assertEqual(
                Counter(pair["pair_type"] for pair in report["pairs"]),
                Counter({"different_version_same_transmission": pair_count}),
                name,
            )
            expected_not_comparable = {0, 1} if name == "ecog120" else {0}
            self.assertEqual(
                {pair["summary"]["technical"]["not_comparable"] for pair in report["pairs"]},
                expected_not_comparable,
                name,
            )

    def test_comparison_summaries_are_stable(self) -> None:
        for name, scope in SCOPES.items():
            summary = self.comparison[name]["summary"]
            technical_comparisons = scope["technical_comparisons"]
            pair_count = scope["pair_count"]
            equipment_comparisons = pair_count * 58
            self.assertEqual(
                summary["technical"],
                {
                    "comparisons": technical_comparisons,
                    "different": scope.get("technical_differences", 0),
                    "equal": technical_comparisons - scope.get("technical_differences", 0) - scope.get("technical_not_comparable", 0),
                    "not_comparable": scope.get("technical_not_comparable", 0),
                },
                name,
            )
            self.assertEqual(
                summary["prices"],
                {
                    "comparisons": pair_count,
                    "different": scope["different_prices"],
                    "equal": scope["equal_prices"],
                    "not_comparable": 0,
                },
                name,
            )
            self.assertEqual(
                summary["equipment"],
                {
                    "comparisons": equipment_comparisons,
                    "different": scope["equipment_differences"],
                    "equal": equipment_comparisons - scope["equipment_differences"],
                    "not_comparable": 0,
                },
                name,
            )
            self.assertEqual(summary["total_differences"], scope["total_differences"], name)

    def test_evidence_summary_preserves_historical_not_stated_slot(self) -> None:
        empty = {
            "ambiguous": 0,
            "found": 0,
            "not_stated": 0,
            "out_of_scope": 0,
            "total": 0,
        }
        historical_not_stated = {
            "ambiguous": 0,
            "found": 0,
            "not_stated": 1,
            "out_of_scope": 0,
            "total": 1,
        }
        for name, report in self.comparison.items():
            expected = historical_not_stated if name == "ecog120" else empty
            self.assertEqual(report["evidence_summary"], expected, name)

    def test_reporting_denominators_remain_independent(self) -> None:
        default = comparison.collect_report(
            REPOSITORY,
            REPOSITORY / comparison.DEFAULT_COMPLETENESS_SPEC,
            REPOSITORY / comparison.DEFAULT_EVIDENCE_SPEC,
        )
        self.assertEqual(default["scope"]["reporting_configurations"], 7)
        self.assertEqual(len(default["pairs"]), 21)
        # The seven-configuration portfolio is intentionally dynamic: newly
        # source-backed observations can change the number of differences
        # without changing the comparison contract. Assert the stable invariant
        # that the aggregate equals the sum of its independently scoped domains.
        summary = default["summary"]
        self.assertEqual(
            summary["total_differences"],
            sum(summary[domain]["different"] for domain in ("prices", "technical", "equipment")),
        )
        self.assertEqual(
            summary["total_differences"],
            sum(
                sum(
                    item["comparison"] == "different"
                    for domain in ("prices", "technical", "equipment")
                    for item in pair[domain]
                )
                for pair in default["pairs"]
            ),
        )
        scope_sets = [scope["configurations"] for scope in SCOPES.values()]
        for index, current in enumerate(scope_sets):
            for other in scope_sets[index + 1:]:
                self.assertTrue(current.isdisjoint(other))
        self.assertEqual(sum(len(scope) for scope in scope_sets), 24)


if __name__ == "__main__":
    unittest.main()
