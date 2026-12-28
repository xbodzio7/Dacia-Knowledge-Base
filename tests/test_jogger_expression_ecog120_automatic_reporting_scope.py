from __future__ import annotations

import csv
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
EVIDENCE = REPOSITORY / "data/reporting/jogger_expression_ecog120_automatic_gap_evidence.spec"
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
        self.assertEqual(scope["technical_slots"], 57)
        self.assertEqual(scope["equipment_attributes"], 60)
        self.assertEqual(scope["sources"], 1)

    def test_technical_coverage_reflects_published_automatic_elasticity(self) -> None:
        self.assertEqual(
            self.completeness["technical"],
            {
                "applicable": 113,
                "coverage_percent": "100.00",
                "denominator": 114,
                "missing": 0,
                "not_applicable": 1,
                "present": 113,
            },
        )
        unresolved = {
            (item["configuration_code"], item["fuel_type_code"])
            for item in self.completeness["gaps"]["technical"]
        }
        self.assertEqual(unresolved, set())
        self.assertEqual(self.completeness["equipment"]["denominator"], 120)
        self.assertEqual(self.completeness["equipment"]["applicable"], 119)
        self.assertEqual(self.completeness["equipment"]["not_applicable"], 1)
        self.assertEqual(self.completeness["equipment"]["missing"], 0)
        self.assertEqual(self.completeness["gaps"]["equipment"], [])

    def test_source_coverage_remains_bounded_to_current_cennik(self) -> None:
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
        technical = self.coverage["records"]["technical"]
        self.assertEqual(technical["present"] + technical["missing"], technical["expected"])
        # This report is deliberately bounded to the current cennik source.
        # Four slots explicitly owned by other brochure sources are outside this
        # denominator; the four cennik-owned elasticity slots remain unresolved.
        self.assertEqual(technical["expected"], 110)
        self.assertEqual(technical["present"], 106)
        self.assertEqual(technical["missing"], 4)
        self.assertEqual(self.coverage["records"]["equipment"]["present"], 119)
        self.assertEqual(self.coverage["records"]["equipment"]["missing"], 0)
        self.assertEqual(self.coverage["records"]["prices"]["present"], 2)
        self.assertEqual(self.coverage["records"]["prices"]["missing"], 0)
        self.assertEqual(
            {
                (gap["configuration_code"], gap["attribute_code"], gap["fuel_type_code"])
                for gap in self.coverage["gaps"]
            },
            {
                ("jogger_expression_5seat_ecog120_automatic", "elasticity_80_120", "lpg"),
                ("jogger_expression_5seat_ecog120_automatic", "elasticity_80_120", "petrol"),
                ("jogger_expression_7seat_ecog120_automatic", "elasticity_80_120", "lpg"),
                ("jogger_expression_7seat_ecog120_automatic", "elasticity_80_120", "petrol"),
            },
        )
        self.assertTrue(
            all(gap["area"] == "technical" and gap["state"] == "record_missing"
                for gap in self.coverage["gaps"])
        )

    def test_current_catalogue_rows_and_equipment_states_are_exact(self) -> None:
        with (REPOSITORY / "data/master/configurations.csv").open(encoding="utf-8", newline="") as stream:
            configurations = {row["code"]: row for row in csv.DictReader(stream)}
        self.assertEqual(configurations["jogger_expression_5seat_ecog120_automatic"]["status"], "active")
        self.assertEqual(configurations["jogger_expression_7seat_ecog120_automatic"]["status"], "active")
        self.assertEqual(configurations["jogger_essential_7seat_ecog120_manual"]["status"], "inactive")
        self.assertEqual(configurations["jogger_journey_5seat_ecog120_automatic"]["status"], "inactive")
        self.assertEqual(configurations["jogger_expression_5seat_tce110_manual"]["status"], "inactive")

        with (REPOSITORY / "data/master/configuration_prices.csv").open(encoding="utf-8", newline="") as stream:
            prices = {row["configuration_code"]: row for row in csv.DictReader(stream) if row["source_code"] == "src_pl_jogger_price_my26_20261208"}
        self.assertEqual(prices["jogger_expression_5seat_ecog120_automatic"]["amount"], "88950")
        self.assertEqual(prices["jogger_expression_7seat_ecog120_automatic"]["amount"], "93450")
        self.assertEqual(prices["jogger_expression_5seat_ecog120_automatic"]["price_date"], "2026-12-08")
        self.assertEqual(prices["jogger_expression_7seat_ecog120_automatic"]["price_date"], "2026-12-08")

        with (REPOSITORY / "data/master/configuration_attribute_availability.csv").open(encoding="utf-8", newline="") as stream:
            availability = list(csv.DictReader(stream))
        for code in CONFIGURATIONS:
            latest = {}
            for row in availability:
                if row["configuration_code"] == code and row["attribute_code"] in {
                    "roof_rails", "modular_roof_rails", "cargo_cover", "front_12v_socket",
                    "spare_wheel_type", "wireless_charging", "automatic_climate_control",
                    "electronic_parking_brake", "keyless_entry", "manual_air_conditioning",
                }:
                    if row["attribute_code"] not in latest or row["observation_date"] > latest[row["attribute_code"]]["observation_date"]:
                        latest[row["attribute_code"]] = row
            self.assertEqual(latest["roof_rails"]["availability_status"], "not_available")
            self.assertEqual(latest["modular_roof_rails"]["availability_status"], "standard")
            self.assertEqual(latest["cargo_cover"]["availability_status"], "standard")
            for attribute in ("automatic_climate_control", "electronic_parking_brake", "keyless_entry", "manual_air_conditioning"):
                self.assertEqual(latest[attribute]["availability_status"], "standard")
        with_window = [
            row for row in availability
            if row["configuration_code"] == "jogger_expression_7seat_ecog120_automatic"
            and row["attribute_code"] == "third_row_opening_window"
        ]
        self.assertEqual(with_window[-1]["availability_status"], "not_available")

    def test_five_and_seven_seat_configurations_compare_without_price_gaps(self) -> None:
        self.assertEqual(len(self.comparison["pairs"]), 1)
        pair = self.comparison["pairs"][0]
        self.assertEqual(pair["pair_type"], "same_version_same_transmission")
        self.assertEqual(pair["summary"]["prices"]["different"], 1)
        self.assertEqual(self.comparison["evidence_summary"], {
            "total": 0, "ambiguous": 0, "found": 0, "not_stated": 0, "out_of_scope": 0,
        })


if __name__ == "__main__":
    unittest.main()
