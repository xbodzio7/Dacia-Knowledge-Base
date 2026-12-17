from __future__ import annotations

import csv
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

MODULE_PATH = Path(__file__).resolve().parents[1] / "tools" / "bigster_current_cennik_voltage_row_reconciliation.py"
SPEC = importlib.util.spec_from_file_location("bigster_voltage_reconciliation", MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(MODULE)


class BigsterCurrentCennikVoltageReconciliationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        for directory in ("data/imports/configuration_values", "data/master"):
            (self.root / directory).mkdir(parents=True, exist_ok=True)
        spec = {
            "kind": "configuration_attribute_values",
            "attribute_code": "hybrid_system_voltage",
            "observation_date": "2026-11-02",
            "fuel_type_code": "",
            "rows": [
                {"configuration_code": code, "source_code": MODULE.SOURCE, "value": "280"}
                for code in (
                    "bigster_expression_hybrid155_4x2_automatic",
                    "bigster_extreme_hybrid155_4x2_automatic",
                    "bigster_journey_hybrid155_4x2_automatic",
                )
            ],
        }
        (self.root / MODULE.SPEC_PATH).write_text(json.dumps(spec), encoding="utf-8")
        with (self.root / MODULE.SOURCE_REGISTRY_PATH).open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=("code", "sha256", "document_date"))
            writer.writeheader()
            writer.writerow({"code": MODULE.SOURCE, "sha256": MODULE.SOURCE_SHA256, "document_date": MODULE.DATE})
        self.master_path = self.root / MODULE.MASTER_PATH
        self.fields = ("configuration_code", "code", "attribute_code", "fuel_type_code", "gear_number", "value", "observation_date", "source_code", "notes")

    def tearDown(self) -> None:
        self.temp.cleanup()

    def write_master(self, rows) -> None:
        with self.master_path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=self.fields)
            writer.writeheader()
            writer.writerows(rows)

    def valid_rows(self):
        return [
            {"configuration_code": code, "code": f"voltage_{index}", "attribute_code": "hybrid_system_voltage",
             "fuel_type_code": "", "gear_number": "", "value": "280", "observation_date": MODULE.DATE,
             "source_code": MODULE.SOURCE, "notes": ""}
            for index, code in enumerate((
                "bigster_expression_hybrid155_4x2_automatic",
                "bigster_extreme_hybrid155_4x2_automatic",
                "bigster_journey_hybrid155_4x2_automatic",
            ))
        ]

    def test_three_exact_current_source_rows_pass(self) -> None:
        self.write_master(self.valid_rows())
        result = MODULE.reconcile(self.root)
        self.assertEqual(result["status"], "pass")
        self.assertEqual(result["totals"]["exact_matches"], 3)
        self.assertEqual(result["totals"]["master_mutations"], 0)

    def test_changed_master_value_requires_update(self) -> None:
        rows = self.valid_rows()
        rows[0]["value"] = "200"
        self.write_master(rows)
        result = MODULE.reconcile(self.root)
        self.assertEqual(result["status"], "review_required")
        self.assertEqual(result["disposition_counts"]["requires_update"], 1)

    def test_duplicate_natural_key_requires_review(self) -> None:
        rows = self.valid_rows()
        rows.append(dict(rows[0]))
        self.write_master(rows)
        result = MODULE.reconcile(self.root)
        self.assertEqual(result["status"], "review_required")
        self.assertEqual(result["disposition_counts"]["needs_review"], 1)


if __name__ == "__main__":
    unittest.main()
