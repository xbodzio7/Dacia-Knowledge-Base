from __future__ import annotations

import csv
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import import_configuration_prices as importer


class ConfigurationPriceImportTests(unittest.TestCase):
    def _fixture(self, root: Path) -> Path:
        (root / "data/master").mkdir(parents=True)
        (root / "sources").mkdir()
        source_path = root / "sources/cennik.pdf"
        source_path.write_bytes(b"fixture official cennik")
        digest = hashlib.sha256(source_path.read_bytes()).hexdigest()
        with (root / "data/master/sources.csv").open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=[
                "id", "code", "source_type", "title", "publisher", "market",
                "document_date", "external_reference", "file_path", "sha256", "status", "notes"
            ])
            writer.writeheader()
            writer.writerow({
                "id": "1", "code": "SRC_PL", "source_type": "price_list",
                "title": "Official MY26 cennik", "publisher": "Dacia", "market": "PL",
                "document_date": "2026-12-01", "external_reference": "https://example.invalid/cennik.pdf",
                "file_path": "sources/cennik.pdf", "sha256": digest, "status": "active", "notes": ""
            })
        with (root / "data/master/configurations.csv").open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=["id", "code", "version_code", "powertrain_label", "transmission_type", "status", "notes"])
            writer.writeheader()
            writer.writerow({"id": "1", "code": "demo_expression_manual", "version_code": "demo_expression",
                             "powertrain_label": "Eco-G 120", "transmission_type": "manual", "status": "active", "notes": ""})
        with (root / "data/master/configuration_prices.csv").open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=importer.FIELDS)
            writer.writeheader()
            writer.writerow({"id": "1", "code": "old_price", "configuration_code": "old_cfg", "market": "PL",
                             "price_type": "catalog_gross", "amount": "40000", "currency_code": "PLN",
                             "price_date": "2026-01-01", "source_code": "OLD", "notes": ""})
        package = root / "project/packages/demo_price_package"
        package.mkdir(parents=True)
        spec = package / "prices.json"
        spec.write_text(json.dumps({
            "version": 1, "kind": "configuration_prices", "id_start": 2,
            "observation_date": "2026-12-02", "source_page": 1,
            "source_section": "Catalogue prices",
            "notes_template": "Printed page {page}; source text: {source_text}",
            "rows": [{
                "configuration_code": "demo_expression_manual", "source_code": "SRC_PL",
                "amount": "65000", "price_date": "2026-12-01",
                "source_text": "Expression Eco-G 120: 65 000 PLN"
            }]
        }), encoding="utf-8")
        return spec

    def test_price_spec_plans_and_applies_exact_catalogue_row(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            spec_path = self._fixture(root)
            with patch.object(importer, "extract_page_candidates",
                              return_value=[("page text", "Catalogue prices Expression Eco-G 120: 65 000 PLN")]):
                spec = importer.load_spec(spec_path)
                plan = importer.plan_import(root, spec)
                self.assertEqual(len(plan.missing_rows), 1)
                self.assertEqual(plan.missing_rows[0]["amount"], "65000")
                applied = importer.apply_import(root, spec)
                self.assertEqual(len(applied.missing_rows), 0)
                self.assertEqual(applied.expected_rows[0]["price_type"], "catalog_gross")

    def test_price_spec_rejects_noncanonical_or_zero_amount(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            spec_path = self._fixture(Path(temporary))
            payload = json.loads(spec_path.read_text(encoding="utf-8"))
            payload["rows"][0]["amount"] = "0"
            spec_path.write_text(json.dumps(payload), encoding="utf-8")
            with self.assertRaisesRegex(importer.ImportSpecError, "positive integer"):
                importer.load_spec(spec_path)

    def test_source_page_evidence_mismatch_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            spec_path = self._fixture(root)
            with patch.object(importer, "extract_page_candidates",
                              return_value=[("page text", "Catalogue prices Expression Eco-G 120: 64 000 PLN")]):
                with self.assertRaisesRegex(importer.ImportSpecError, "does not contain declared price evidence"):
                    importer.plan_import(root, importer.load_spec(spec_path))


if __name__ == "__main__":
    unittest.main()
