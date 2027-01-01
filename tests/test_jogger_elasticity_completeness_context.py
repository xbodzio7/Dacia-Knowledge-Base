from __future__ import annotations

import csv
import json
import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from configuration_lifecycle import is_available_on_source_date  # noqa: E402
SCOPE_PATHS = (
    "data/reporting/jogger_ecog120_manual_completeness.json",
    "data/reporting/jogger_ecog120_automatic_completeness.json",
    "data/reporting/jogger_hybrid155_automatic_completeness.json",
    "data/reporting/jogger_tce110_manual_completeness.json",
)


class JoggerElasticityCompletenessContextTest(unittest.TestCase):
    def test_aligner_check_mode(self) -> None:
        result = subprocess.run(
            [sys.executable, "tools/align_jogger_elasticity_completeness_context.py", "--check"],
            cwd=ROOT,
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_all_jogger_elasticity_slots_use_fourth_gear(self) -> None:
        slot_count = 0
        for relative in SCOPE_PATHS:
            payload = json.loads((ROOT / relative).read_text(encoding="utf-8"))
            slots = [
                slot for slot in payload["technical_slots"]
                if slot["attribute_code"] == "elasticity_80_120"
            ]
            self.assertTrue(slots, relative)
            self.assertTrue(all(slot.get("gear_number") == "4" for slot in slots), relative)
            slot_count += len(slots)
        self.assertEqual(slot_count, 6)

    def test_original_historical_scope_and_four_later_exact_rows(self) -> None:
        later_configurations = {
            "jogger_expression_5seat_ecog120_automatic",
            "jogger_expression_7seat_ecog120_automatic",
        }
        source_code = "src_pl_jogger_brochure_20251217"
        source_date = "2025-12-17"
        with (ROOT / "data/master/configuration_attribute_values.csv").open(
            encoding="utf-8-sig", newline=""
        ) as handle:
            all_rows = list(csv.DictReader(handle))
        observations = [
            row for row in all_rows
            if row["source_code"] == source_code
            and row["attribute_code"] == "elasticity_80_120"
        ]
        historical_observations = [
            row for row in observations
            if row["configuration_code"] not in later_configurations
        ]
        imported_later = [
            row for row in observations
            if row["configuration_code"] in later_configurations
        ]
        self.assertEqual(len(historical_observations), 32)
        self.assertEqual(len(imported_later), 4)
        expected_later = {
            ("jogger_expression_5seat_ecog120_automatic", "lpg", "4"): ("8.3", "9371"),
            ("jogger_expression_5seat_ecog120_automatic", "petrol", "4"): ("9.2", "9372"),
            ("jogger_expression_7seat_ecog120_automatic", "lpg", "4"): ("8.7", "9373"),
            ("jogger_expression_7seat_ecog120_automatic", "petrol", "4"): ("9.5", "9374"),
        }
        self.assertEqual(
            {
                (row["configuration_code"], row["fuel_type_code"], row["gear_number"]):
                (row["value"], row["id"])
                for row in imported_later
            },
            expected_later,
        )
        self.assertTrue(all(row["observation_date"] == source_date for row in imported_later))

        with (ROOT / "data/master/configurations.csv").open(
            encoding="utf-8-sig", newline=""
        ) as handle:
            configurations = {row["code"]: row for row in csv.DictReader(handle)}
        with (ROOT / "data/master/source_configurations.csv").open(
            encoding="utf-8-sig", newline=""
        ) as handle:
            linked_configurations = {
                row["configuration_code"]
                for row in csv.DictReader(handle)
                if row["source_code"] == source_code
                and row["configuration_code"] not in later_configurations
            }
        historically_available = {
            code
            for code in linked_configurations
            if code in configurations
            and is_available_on_source_date(configurations[code], source_date)
        }
        observed_configurations = {
            row["configuration_code"] for row in historical_observations
        }
        self.assertEqual(len(observed_configurations), 22)
        self.assertTrue(observed_configurations <= historically_available)
        self.assertTrue(all(row["gear_number"] == "4" for row in observations))
        self.assertTrue(
            all(row["fuel_type_code"] in {"lpg", "petrol"} for row in observations)
        )


if __name__ == "__main__":
    unittest.main()
