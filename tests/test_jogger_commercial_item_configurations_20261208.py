from __future__ import annotations

import csv
import hashlib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE_CODE = "src_pl_jogger_price_my26_20261208"
CONFIGURATIONS = {
    "jogger_expression_5seat_ecog120_automatic",
    "jogger_expression_7seat_ecog120_automatic",
}


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


class JoggerCurrentCennikCommercialMappingTests(unittest.TestCase):
    def test_current_source_links_statuses_and_commercial_mappings(self) -> None:
        snapshot_path = ROOT / "project" / "sources" / "jogger-my26-20261208-official-pdf-web-snapshot.json"
        snapshot = json.loads(snapshot_path.read_text(encoding="utf-8"))
        self.assertEqual(snapshot["source_code"], SOURCE_CODE)
        self.assertEqual(snapshot["effective_date"], "2026-12-08")
        self.assertTrue(snapshot["raw_pdf_archived"])

        sources = read_csv(ROOT / "data" / "master" / "sources.csv")
        source = next(row for row in sources if row["code"] == SOURCE_CODE)
        pdf_path = ROOT / "PDF" / "Cenniki" / "DACIA JOGGER cennik MY26 20261208.pdf"
        self.assertTrue(pdf_path.is_file())
        self.assertEqual(source["sha256"], hashlib.sha256(pdf_path.read_bytes()).hexdigest())
        self.assertEqual(source["file_path"], "project/sources/jogger-my26-20261208-official-pdf-web-snapshot.json")

        source_links = read_csv(ROOT / "data" / "master" / "source_configurations.csv")
        linked = {row["configuration_code"] for row in source_links if row["source_code"] == SOURCE_CODE}
        self.assertEqual(linked, {
            "jogger_essential_5seat_ecog120_manual",
            "jogger_expression_5seat_ecog120_manual",
            "jogger_expression_7seat_ecog120_manual",
            "jogger_expression_5seat_ecog120_automatic",
            "jogger_expression_7seat_ecog120_automatic",
            "jogger_expression_5seat_hybrid155_automatic",
            "jogger_expression_7seat_hybrid155_automatic",
            "jogger_extreme_5seat_ecog120_manual",
            "jogger_extreme_7seat_ecog120_manual",
            "jogger_extreme_5seat_ecog120_automatic",
            "jogger_extreme_7seat_ecog120_automatic",
            "jogger_extreme_5seat_hybrid155_automatic",
            "jogger_extreme_7seat_hybrid155_automatic",
        })

        availability = read_csv(ROOT / "data" / "master" / "configuration_attribute_availability.csv")
        new_rows = [row for row in availability if row["configuration_code"] in CONFIGURATIONS and row["source_code"] == SOURCE_CODE]
        self.assertEqual(len(new_rows), 113)
        by_key = {(row["configuration_code"], row["attribute_code"]): row["availability_status"] for row in new_rows}
        for configuration in CONFIGURATIONS:
            for attribute in ("automatic_climate_control", "electronic_parking_brake", "keyless_entry", "manual_air_conditioning"):
                self.assertEqual(by_key[(configuration, attribute)], "standard")
            self.assertEqual(by_key[(configuration, "heated_front_seats")], "optional")
            self.assertEqual(by_key[(configuration, "navigation_system")], "optional")

        spec = read_csv(ROOT / "data" / "imports" / "jogger_commercial_item_configurations_20261208.csv")
        master = read_csv(ROOT / "data" / "master" / "commercial_item_configurations.csv")
        expected = {
            ("jogger_special_nonmetallic_paint_option", "optional", "2800"),
            ("jogger_media_nav_option", "optional", "1600"),
            ("jogger_heated_front_seats_option", "optional", "700"),
            ("jogger_winter_package", "not_available", ""),
            ("jogger_drive_package", "not_available", ""),
        }
        self.assertEqual(len(spec), 16)
        for configuration in CONFIGURATIONS:
            subset = [row for row in spec if row["configuration_code"] == configuration]
            self.assertEqual({(row["commercial_item_code"], row["availability_status"], row["amount"]) for row in subset}, expected)
        extreme_configurations = {
            "jogger_extreme_5seat_ecog120_manual",
            "jogger_extreme_7seat_ecog120_manual",
            "jogger_extreme_5seat_ecog120_automatic",
            "jogger_extreme_7seat_ecog120_automatic",
            "jogger_extreme_5seat_hybrid155_automatic",
            "jogger_extreme_7seat_hybrid155_automatic",
        }
        package_rows = [row for row in spec if row["configuration_code"] in extreme_configurations]
        self.assertEqual(len(package_rows), 6)
        self.assertEqual({row["commercial_item_code"] for row in package_rows}, {"jogger_heated_front_seats_option"})
        self.assertEqual({row["availability_status"] for row in package_rows}, {"package"})

        spec_codes = {row["code"] for row in spec}
        master_rows = [row for row in master if row["code"] in spec_codes]
        self.assertEqual(len(master_rows), 16)
        self.assertEqual({row["source_code"] for row in master_rows}, {SOURCE_CODE})
        self.assertEqual({row["price_date"] for row in master_rows}, {"2026-12-08"})


if __name__ == "__main__":
    unittest.main()
