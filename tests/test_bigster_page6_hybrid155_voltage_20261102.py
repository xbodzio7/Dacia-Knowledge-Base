from __future__ import annotations

import csv
import hashlib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE_CODE = "src_pl_bigster_price_my26_20261102"
BROCHURE_SOURCE = "src_pl_bigster_brochure_20251210"
OLDER_PRICE_SOURCE = "src_pl_bigster_price_my26_20260703"
SPEC = ROOT / "data/imports/configuration_values/bigster-page6-hybrid155-system-voltage-20261102.json"
PDF = ROOT / "PDF/Cenniki/DACIA BIGSTER cennik MY26 20261102.pdf"
COMPLETENESS = ROOT / "data/reporting/bigster_hybrid155_4x2_automatic_completeness.json"
EXPECTED_SHA = "592f28852118b57fe6bdef75864ea479d9e01bb9af9a166108014eff4ae85b5b"
TARGETS = {
    "bigster_expression_hybrid155_4x2_automatic",
    "bigster_extreme_hybrid155_4x2_automatic",
    "bigster_journey_hybrid155_4x2_automatic",
}


def rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


class BigsterNovember2026Hybrid155VoltageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.spec = json.loads(SPEC.read_text(encoding="utf-8"))
        cls.values = rows(ROOT / "data/master/configuration_attribute_values.csv")

    def test_archived_pdf_hash_and_exact_import_spec(self) -> None:
        self.assertEqual(hashlib.sha256(PDF.read_bytes()).hexdigest(), EXPECTED_SHA)
        self.assertEqual(self.spec["id_start"], 9051)
        self.assertEqual(self.spec["attribute_code"], "hybrid_system_voltage")
        self.assertEqual(self.spec["attribute_contract"], {"data_type": "integer", "unit": "V", "status": "active"})
        self.assertEqual(self.spec["observation_date"], "2026-11-02")
        self.assertEqual(self.spec["source_page"], 6)
        self.assertEqual(self.spec["source_section"], "ELEKTRYFIKACJA")
        self.assertEqual({r["configuration_code"] for r in self.spec["rows"]}, TARGETS)
        self.assertEqual(len(self.spec["rows"]), 3)
        self.assertEqual({r["value"] for r in self.spec["rows"]}, {"280"})
        self.assertEqual({r["source_text"] for r in self.spec["rows"]}, {"280V full hybrid"})

    def test_exact_three_new_master_observations(self) -> None:
        selected = [r for r in self.values if r["source_code"] == SOURCE_CODE and r["attribute_code"] == "hybrid_system_voltage"]
        self.assertEqual(len(selected), 3)
        self.assertEqual({r["configuration_code"] for r in selected}, TARGETS)
        self.assertEqual({r["value"] for r in selected}, {"280"})
        self.assertEqual({r["observation_date"] for r in selected}, {"2026-11-02"})
        self.assertEqual([int(r["id"]) for r in sorted(selected, key=lambda x: int(x["id"]))], [9051, 9052, 9053])

    def test_historical_conflicting_observations_are_preserved(self) -> None:
        for source, expected in ((OLDER_PRICE_SOURCE, "200"), (BROCHURE_SOURCE, "280")):
            selected = [r for r in self.values if r["source_code"] == source and r["attribute_code"] == "hybrid_system_voltage" and r["configuration_code"] in TARGETS]
            self.assertEqual(len(selected), 3)
            self.assertEqual({r["value"] for r in selected}, {expected})
        all_rows = [r for r in self.values if r["attribute_code"] == "hybrid_system_voltage" and r["configuration_code"] in TARGETS]
        self.assertEqual(len(all_rows), 9)

    def test_source_relationships_are_limited_to_exact_targets(self) -> None:
        selected = [r for r in rows(ROOT / "data/master/source_configurations.csv") if r["source_code"] == SOURCE_CODE]
        self.assertEqual(len(selected), 3)
        self.assertEqual({r["configuration_code"] for r in selected}, TARGETS)
        self.assertEqual({r["relationship"] for r in selected}, {"documents"})

    def test_scope_already_declares_the_voltage_slot(self) -> None:
        scope = json.loads(COMPLETENESS.read_text(encoding="utf-8"))
        self.assertEqual({r["configuration_code"] for r in scope["configurations"]}, TARGETS)
        self.assertIn({"attribute_code": "hybrid_system_voltage", "fuel_type_code": ""}, scope["technical_slots"])

    def test_source_registry_retains_archived_source_identity(self) -> None:
        selected = [r for r in rows(ROOT / "data/master/sources.csv") if r["code"] == SOURCE_CODE]
        self.assertEqual(len(selected), 1)
        self.assertEqual(selected[0]["document_date"], "2026-11-02")
        self.assertEqual(selected[0]["sha256"], EXPECTED_SHA)
        self.assertEqual(selected[0]["file_path"], "PDF/Cenniki/DACIA BIGSTER cennik MY26 20261102.pdf")


if __name__ == "__main__":
    unittest.main()
