from __future__ import annotations

import csv
import unittest
from pathlib import Path

REPOSITORY = Path(__file__).resolve().parents[1]
MASTER = REPOSITORY / "data" / "master"
VALUE_PATH = MASTER / "configuration_attribute_values.csv"
AVAILABILITY_PATH = MASTER / "configuration_attribute_availability.csv"

EXPECTED_VALUES = {
    ("sandero_stepway_iii_extreme_ecog120_manual", "centre_console_variant"): ("storage with armrest", "src_pl_cfgpdf_sandero_stepway_iii_extreme_ecog120_manual_20260809", "Exact saved configurator PDF page 3: środkowa konsola ze schowkiem i podłokietnikiem"),
    ("sandero_stepway_iii_extreme_ecog120_manual", "particulate_filter"): ("true", "src_pl_cfgpdf_sandero_stepway_iii_extreme_ecog120_manual_20260809", "Exact saved configurator PDF page 4: filtr cząstek stałych"),
    ("jogger_extreme_5seat_ecog120_manual", "centre_console_variant"): ("storage with armrest", "src_pl_cfgpdf_jogger_extreme_5seat_ecog120_manual_20260809", "Exact saved configurator PDF page 3: środkowa konsola ze schowkiem i podłokietnikiem"),
    ("jogger_extreme_5seat_ecog120_manual", "steering_wheel_material"): ("eco_leather", "src_pl_cfgpdf_jogger_extreme_5seat_ecog120_manual_20260809", "Exact saved configurator PDF page 3: kierownica pokryta skórą ekologiczną"),
    ("jogger_extreme_5seat_ecog120_manual", "particulate_filter"): ("true", "src_pl_cfgpdf_jogger_extreme_5seat_ecog120_manual_20260809", "Exact saved configurator PDF page 4: filtr cząstek stałych"),
    ("jogger_extreme_7seat_ecog120_manual", "centre_console_variant"): ("storage with armrest", "src_pl_cfgpdf_jogger_extreme_7seat_ecog120_manual_20260809", "Exact saved configurator PDF page 3: środkowa konsola ze schowkiem i podłokietnikiem"),
    ("jogger_extreme_7seat_ecog120_manual", "steering_wheel_material"): ("eco_leather", "src_pl_cfgpdf_jogger_extreme_7seat_ecog120_manual_20260809", "Exact saved configurator PDF page 3: kierownica pokryta skórą ekologiczną"),
    ("jogger_extreme_7seat_ecog120_manual", "particulate_filter"): ("true", "src_pl_cfgpdf_jogger_extreme_7seat_ecog120_manual_20260809", "Exact saved configurator PDF page 4: filtr cząstek stałych"),
}

EXPECTED_AVAILABILITY = {
    (configuration, attribute): (status, source, phrase)
    for configuration, source in (
        ("jogger_extreme_5seat_ecog120_manual", "src_pl_cfgpdf_jogger_extreme_5seat_ecog120_manual_20260809"),
        ("jogger_extreme_7seat_ecog120_manual", "src_pl_cfgpdf_jogger_extreme_7seat_ecog120_manual_20260809"),
    )
    for attribute, status, phrase in (
        ("alcohol_interlock_preparation", "standard", "przygotowanie do montażu blokady alkoholowej"),
        ("seat_belt_reminder", "standard", "ostrzeżenie o niezapięciu pasów"),
        ("driver_seat_belt_height_adjustment", "not_available", "pas bezpieczeństwa kierowcy bez regulacji wysokości"),
        ("rear_three_point_seat_belts", "standard", "3 punktowe tylne pasy bezpieczeństwa z napinaczem pirotechnicznym na bocznych fotelach"),
        ("automatic_door_locking", "standard", "automatyczne zamykanie drzwi po ruszeniu"),
    )
}

def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


class ConfiguratorResidualFactsTests(unittest.TestCase):
    def test_exact_saved_configurator_residual_facts_and_provenance(self) -> None:
        values = read_rows(VALUE_PATH)
        availability = read_rows(AVAILABILITY_PATH)
        for (configuration, attribute), (expected_value, source, note) in EXPECTED_VALUES.items():
            matches = [
                row for row in values
                if row["configuration_code"] == configuration
                and row["attribute_code"] == attribute
                and row["source_code"] == source
                and row["observation_date"] == "2026-08-09"
                and row["value"] == expected_value
                and row["notes"] == note
            ]
            self.assertEqual(len(matches), 1, (configuration, attribute, matches))
        for (configuration, attribute), (status, source, phrase) in EXPECTED_AVAILABILITY.items():
            matches = [
                row for row in availability
                if row["configuration_code"] == configuration
                and row["attribute_code"] == attribute
                and row["source_code"] == source
                and row["observation_date"] == "2026-08-09"
                and row["availability_status"] == status
                and row["notes"] == f"Exact saved configurator PDF page 4: {phrase}"
            ]
            self.assertEqual(len(matches), 1, (configuration, attribute, matches))


if __name__ == "__main__":
    unittest.main()
