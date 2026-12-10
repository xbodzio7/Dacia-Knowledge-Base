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

AS_OF = "2026-06-26"
SPEC = REPOSITORY / "data/reporting/sandero_stepway_ecog120_automatic_completeness.json"
EVIDENCE = REPOSITORY / "data/reporting/sandero_stepway_ecog120_automatic_gap_evidence.json"
CONFIGURATIONS = {"sandero_stepway_iii_expression_ecog120_automatic", "sandero_stepway_iii_extreme_ecog120_automatic"}
EXPECTED_TECHNICAL = {'applicable': 134, 'coverage_percent': '97.01', 'denominator': 134, 'missing': 4, 'not_applicable': 0, 'present': 130}
EXPECTED_EQUIPMENT = {'applicable': 138,
 'coverage_percent': '89.13',
 'denominator': 138,
 'missing': 15,
 'not_applicable': 0,
 'not_available': 7,
 'optional': 0,
 'recorded': 123,
 'standard': 116,
 'unknown': 0}
EXPECTED_SOURCE_REGISTRATION = {'expected': 2, 'future': 0, 'inactive': 0, 'metadata_complete': 2, 'missing': 0, 'registered': 2}
EXPECTED_AREAS = {'covered': 4, 'denominator': 8, 'missing': 0, 'partial': 4, 'source_missing': 0}
EXPECTED_SECTIONS = {'covered': 61, 'denominator': 72, 'missing': 2, 'not_applicable': 0, 'partial': 9, 'source_missing': 0}
EXPECTED_COMPARISON_SUMMARY = {'prices': {'comparisons': 1, 'equal': 0, 'different': 1, 'not_comparable': 0},
 'technical': {'comparisons': 71, 'equal': 61, 'different': 8, 'not_comparable': 2},
 'equipment': {'comparisons': 69, 'equal': 56, 'different': 1, 'not_comparable': 12},
 'total_differences': 10}
EXPECTED_EVIDENCE_SUMMARY = {'total': 19, 'ambiguous': 0, 'found': 0, 'not_stated': 11, 'out_of_scope': 8}
EXPECTED_PAIR_TYPES = {'different_version_same_transmission': 1}
EXPECTED_NOT_COMPARABLE = {'technical': 2, 'equipment': 12, 'prices': 0}
EXPECTED_RANGED = 3
EXPECTED_TECHNICAL_GAPS = 4
EXPECTED_EQUIPMENT_GAPS = 15
EXPECTED_COVERAGE_GAPS = 19


class SanderoStepwayEcoG120AutomaticReportingScopeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.completeness = completeness.collect_report(REPOSITORY, SPEC, AS_OF)
        cls.coverage = source_coverage.collect_report(REPOSITORY, SPEC, AS_OF)
        cls.comparison = comparison.collect_report(REPOSITORY, SPEC, EVIDENCE, AS_OF)

    def test_scope_selects_exactly_two_automatic_configurations(self) -> None:
        scope = self.completeness["scope"]
        self.assertEqual(set(scope["reporting_configuration_codes"]), CONFIGURATIONS)
        self.assertEqual(scope["reporting_configurations"], 2)
        self.assertEqual(scope["technical_slots"], 67)
        self.assertEqual(scope["equipment_attributes"], 69)
        self.assertEqual(scope["sources"], 2)

    def test_completeness_preserves_full_denominators_and_explicit_gaps(self) -> None:
        self.assertEqual(self.completeness["technical"], EXPECTED_TECHNICAL)
        self.assertEqual(self.completeness["equipment"], EXPECTED_EQUIPMENT)
        self.assertEqual(len(self.completeness["gaps"]["technical"]), EXPECTED_TECHNICAL_GAPS)
        self.assertEqual(len(self.completeness["gaps"]["equipment"]), EXPECTED_EQUIPMENT_GAPS)

    def test_source_coverage_preserves_partial_and_missing_sections(self) -> None:
        self.assertEqual(self.coverage["source_registration"], EXPECTED_SOURCE_REGISTRATION)
        self.assertEqual(self.coverage["areas"], EXPECTED_AREAS)
        self.assertEqual(self.coverage["sections"], EXPECTED_SECTIONS)
        self.assertEqual(self.coverage["records"]["technical"]["present"], 122)  # Source-coverage scope excludes six model/configuration-only slots.
        self.assertEqual(self.coverage["records"]["equipment"]["present"], EXPECTED_EQUIPMENT["recorded"])
        self.assertEqual(self.coverage["records"]["prices"]["present"], 2)
        self.assertEqual(len(self.coverage["gaps"]), EXPECTED_COVERAGE_GAPS)

    def test_single_pair_is_same_transmission_and_evidence_aware(self) -> None:
        pairs = self.comparison["pairs"]
        self.assertEqual(len(pairs), 1)
        self.assertEqual(Counter(pair["pair_type"] for pair in pairs), Counter(EXPECTED_PAIR_TYPES))
        for domain, expected in EXPECTED_NOT_COMPARABLE.items():
            self.assertEqual(sum(pair["summary"][domain]["not_comparable"] for pair in pairs), expected)

    def test_comparison_summary_reconciles_to_pair_level_results(self) -> None:
        summary = self.comparison["summary"]
        for domain in ("prices", "technical", "equipment"):
            for metric in ("comparisons", "equal", "different", "not_comparable"):
                self.assertEqual(summary[domain][metric], sum(pair["summary"][domain][metric] for pair in self.comparison["pairs"]))
        self.assertEqual(summary["total_differences"], sum(summary[domain]["different"] for domain in ("prices", "technical", "equipment")))

    def test_evidence_decisions_are_preserved_without_inference(self) -> None:
        self.assertEqual(self.comparison["evidence_summary"], EXPECTED_EVIDENCE_SUMMARY)
        ranged = [item for pair in self.comparison["pairs"] for item in pair["technical"] if "minimum_value" in item["left"] or "minimum_value" in item["right"]]
        self.assertEqual(len(ranged), EXPECTED_RANGED)

    def test_two_prices_are_present_and_the_pair_price_differs(self) -> None:
        self.assertEqual(self.coverage["records"]["prices"]["records"], 2)
        self.assertEqual(self.comparison["summary"]["prices"]["different"], 1)


if __name__ == "__main__":
    unittest.main()
