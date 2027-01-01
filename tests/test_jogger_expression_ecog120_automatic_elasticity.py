from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import import_configuration_values as importer  # noqa: E402

SPEC_PATH = (
    ROOT
    / "project"
    / "packages"
    / "jogger_expression_ecog120_automatic_elasticity_20261227_001"
    / "proposed_import_specs"
    / "elasticity_80_120.json"
)


class JoggerExpressionEcoG120AutomaticElasticityTests(unittest.TestCase):
    def test_exact_four_source_backed_rows_are_already_imported(self) -> None:
        spec = importer.load_spec(SPEC_PATH)

        self.assertEqual(spec.attribute_code, "elasticity_80_120")
        self.assertEqual(spec.observation_date, "2025-12-17")
        self.assertEqual(spec.source_page, 19)
        self.assertEqual(spec.id_start, 9371)
        self.assertEqual(len(spec.rows), 4)

        expected = {
            (
                "jogger_expression_5seat_ecog120_automatic",
                "lpg",
                "4",
            ): "8.3",
            (
                "jogger_expression_5seat_ecog120_automatic",
                "petrol",
                "4",
            ): "9.2",
            (
                "jogger_expression_7seat_ecog120_automatic",
                "lpg",
                "4",
            ): "8.7",
            (
                "jogger_expression_7seat_ecog120_automatic",
                "petrol",
                "4",
            ): "9.5",
        }
        actual = {
            (row.configuration_code, row.fuel_type_code, row.gear_number): row.value
            for row in spec.rows
        }
        self.assertEqual(actual, expected)
        self.assertTrue(
            all(
                row.source_code == "src_pl_jogger_brochure_20251217"
                for row in spec.rows
            )
        )

        importer.verify_registered_sources(ROOT, spec, verify_text=False)
        plan = importer.plan_import(ROOT, spec)

        self.assertEqual(len(plan.expected_rows), 4)
        self.assertEqual(len(plan.existing_rows), 4)
        self.assertEqual(plan.missing_rows, ())
        self.assertEqual(
            [row["id"] for row in plan.existing_rows],
            ["9371", "9372", "9373", "9374"],
        )
        self.assertEqual(
            {
                (row["configuration_code"], row["fuel_type_code"], row["gear_number"]): row["value"]
                for row in plan.existing_rows
            },
            expected,
        )


if __name__ == "__main__":
    unittest.main()
