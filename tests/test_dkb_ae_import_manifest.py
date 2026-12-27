from __future__ import annotations

import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from dkb_ae_import_manifest import ManifestError, validate_manifest


class ImportManifestContractTests(unittest.TestCase):
    def _fixture(self, temporary: str) -> tuple[Path, Path, dict]:
        root = Path(temporary)
        package = "sample_import_package"
        package_root = root / "project" / "packages" / package
        (package_root / "proposed_import_specs").mkdir(parents=True)
        (package_root / "evidence").mkdir()
        (root / "sources").mkdir()
        source = root / "sources" / "source.pdf"
        source.write_bytes(b"immutable source bytes")
        digest = hashlib.sha256(source.read_bytes()).hexdigest()
        spec_path = package_root / "proposed_import_specs" / "values.json"
        spec_path.write_text(json.dumps({
            "version": 1,
            "kind": "configuration_attribute_values",
            "id_start": 1,
            "attribute_code": "sample_attribute",
            "attribute_contract": {"data_type": "text", "unit": "", "status": "confirmed"},
            "observation_date": "2026-12-19",
            "fuel_type_code": "",
            "source_page": 7,
            "source_section": "Sample technical table",
            "notes_template": "Page {page}; section {section}; source: {source_text}",
            "rows": [
                {"configuration_code": "CFG_A", "source_code": "SRC_SAMPLE", "value": "A", "source_text": "A"},
                {"configuration_code": "CFG_B", "source_code": "SRC_SAMPLE", "value": "B", "source_text": "B"},
            ],
        }), encoding="utf-8")
        evidence_path = package_root / "evidence" / "page-review.json"
        evidence_path.write_text(json.dumps({
            "source_code": "SRC_SAMPLE",
            "source_sha256": digest,
            "pages": [{"page": 7, "disposition": "reviewed"}],
        }), encoding="utf-8")
        operation = {
            "id": "page7_values",
            "importer_type": "configuration_values",
            "spec_path": spec_path.relative_to(root).as_posix(),
            "source_code": "SRC_SAMPLE",
            "source_path": "sources/source.pdf",
            "source_sha256": digest,
            "evidence_receipt": evidence_path.relative_to(root).as_posix(),
            "page_numbers": [7],
            "configuration_codes": ["CFG_A", "CFG_B"],
            "natural_key_fields": ["configuration_code", "attribute_code", "source_code"],
            "target_tables": ["data/master/configuration_attribute_values.csv"],
        }
        manifest = package_root / "import-manifest.json"
        payload = {"version": 1, "package_id": package, "operations": [operation]}
        manifest.write_text(json.dumps(payload), encoding="utf-8")
        return root, manifest, payload

    def test_valid_manifest_is_only_validated_not_applied(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root, manifest, _ = self._fixture(temporary)
            result = validate_manifest(root, manifest)
            self.assertEqual(result["status"], "manifest_validated_no_import")
            self.assertFalse(result["writes_performed"])
            self.assertEqual(result["operation_count"], 1)

    def test_range_importer_manifest_uses_canonical_range_spec(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root, manifest, payload = self._fixture(temporary)
            operation = payload["operations"][0]
            range_spec = root / operation["spec_path"]
            range_spec.write_text(json.dumps({
                "version": 1,
                "kind": "configuration_attribute_value_ranges",
                "id_start": 1,
                "attribute_code": "sample_numeric_attribute",
                "attribute_contract": {"data_type": "decimal", "unit": "kg", "status": "active"},
                "observation_date": "2026-12-19",
                "fuel_type_code": "",
                "source_page": 7,
                "source_section": "Sample technical table",
                "notes_template": "Page {page}; section {section}; source: {source_text}",
                "rows": [
                    {
                        "configuration_code": "CFG_A",
                        "source_code": "SRC_SAMPLE",
                        "minimum_value": "1.2",
                        "maximum_value": "2.4",
                        "lower_inclusive": True,
                        "upper_inclusive": True,
                        "source_text": "1.2-2.4"
                    },
                    {
                        "configuration_code": "CFG_B",
                        "source_code": "SRC_SAMPLE",
                        "minimum_value": "1.5",
                        "maximum_value": "2.5",
                        "lower_inclusive": True,
                        "upper_inclusive": True,
                        "source_text": "1.5-2.5"
                    }
                ]
            }), encoding="utf-8")
            operation["importer_type"] = "configuration_value_ranges"
            operation["target_tables"] = ["data/master/configuration_attribute_value_ranges.csv"]
            operation["natural_key_fields"] = [
                "configuration_code", "attribute_code", "fuel_type_code", "observation_date"
            ]
            manifest.write_text(json.dumps(payload), encoding="utf-8")
            result = validate_manifest(root, manifest)
            self.assertEqual(result["status"], "manifest_validated_no_import")
            self.assertEqual(result["operations"][0]["importer_type"], "configuration_value_ranges")


    def test_price_importer_manifest_uses_canonical_price_spec(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root, manifest, payload = self._fixture(temporary)
            operation = payload["operations"][0]
            spec_path = root / operation["spec_path"]
            spec_path.write_text(json.dumps({
                "version": 1, "kind": "configuration_prices", "id_start": 1,
                "observation_date": "2026-12-19", "source_page": 7,
                "source_section": "Sample catalogue prices",
                "notes_template": "Page {page}; source: {source_text}",
                "rows": [{
                    "configuration_code": "CFG_A", "source_code": "SRC_SAMPLE",
                    "amount": "65000", "price_date": "2026-12-19",
                    "source_text": "CFG_A 65 000 PLN"
                }]
            }), encoding="utf-8")
            operation["importer_type"] = "configuration_prices"
            operation["configuration_codes"] = ["CFG_A"]
            operation["natural_key_fields"] = [
                "configuration_code", "market", "price_type", "price_date", "source_code"
            ]
            operation["target_tables"] = ["data/master/configuration_prices.csv"]
            manifest.write_text(json.dumps(payload), encoding="utf-8")
            result = validate_manifest(root, manifest)
            self.assertEqual(result["status"], "manifest_validated_no_import")
            self.assertEqual(result["operations"][0]["importer_type"], "configuration_prices")

    def test_availability_importer_manifest_uses_canonical_spec(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root, manifest, payload = self._fixture(temporary)
            operation = payload["operations"][0]
            spec_path = root / operation["spec_path"]
            spec_path.write_text(json.dumps({
                "version": 1, "kind": "configuration_attribute_availability",
                "id_start": 1, "observation_date": "2026-12-19", "source_page": 7,
                "source_section": "Sample equipment matrix",
                "notes_template": "Page {page}; source: {source_text}",
                "rows": [{
                    "configuration_code": "CFG_A", "attribute_code": "heated_front_seats",
                    "availability_status": "optional", "source_code": "SRC_SAMPLE",
                    "source_text": "Heated front seats"
                }]
            }), encoding="utf-8")
            operation["importer_type"] = "configuration_attribute_availability"
            operation["configuration_codes"] = ["CFG_A"]
            operation["natural_key_fields"] = ["configuration_code", "attribute_code", "observation_date", "source_code"]
            operation["target_tables"] = ["data/master/configuration_attribute_availability.csv"]
            manifest.write_text(json.dumps(payload), encoding="utf-8")
            result = validate_manifest(root, manifest)
            self.assertEqual(result["status"], "manifest_validated_no_import")
            self.assertEqual(result["operations"][0]["importer_type"], "configuration_attribute_availability")

    def test_current_cennik_archive_path_is_an_approved_source_root(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root, manifest, payload = self._fixture(temporary)
            source = root / "PDF/Cenniki/sample.pdf"
            source.parent.mkdir(parents=True)
            source.write_bytes((root / "sources/source.pdf").read_bytes())
            payload["operations"][0]["source_path"] = "PDF/Cenniki/sample.pdf"
            manifest.write_text(json.dumps(payload), encoding="utf-8")
            result = validate_manifest(root, manifest)
            self.assertEqual(result["status"], "manifest_validated_no_import")

    def test_source_hash_mismatch_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root, manifest, payload = self._fixture(temporary)
            payload["operations"][0]["source_sha256"] = "0" * 64
            manifest.write_text(json.dumps(payload), encoding="utf-8")
            with self.assertRaisesRegex(ManifestError, "SHA-256 mismatch"):
                validate_manifest(root, manifest)

    def test_unregistered_importer_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root, manifest, payload = self._fixture(temporary)
            payload["operations"][0]["importer_type"] = "arbitrary_shell"
            manifest.write_text(json.dumps(payload), encoding="utf-8")
            with self.assertRaisesRegex(ManifestError, "unregistered importer"):
                validate_manifest(root, manifest)

    def test_unreviewed_page_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root, manifest, payload = self._fixture(temporary)
            payload["operations"][0]["page_numbers"] = [8]
            manifest.write_text(json.dumps(payload), encoding="utf-8")
            with self.assertRaisesRegex(ManifestError, "reviewed page_numbers"):
                validate_manifest(root, manifest)

    def test_spec_cannot_escape_package_directory(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root, manifest, payload = self._fixture(temporary)
            payload["operations"][0]["spec_path"] = "tools/dkb.py"
            manifest.write_text(json.dumps(payload), encoding="utf-8")
            with self.assertRaisesRegex(ManifestError, "stay inside its package"):
                validate_manifest(root, manifest)


    def test_registered_official_brochure_archive_path_is_an_approved_source_root(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root, manifest, payload = self._fixture(temporary)
            source = root / "PDF/Broszury/DACIA JOGGER broszura 20251217.pdf"
            source.parent.mkdir(parents=True)
            source.write_bytes(b"registered official brochure bytes")
            payload["operations"][0]["source_path"] = "PDF/Broszury/DACIA JOGGER broszura 20251217.pdf"
            payload["operations"][0]["source_code"] = "SRC_SAMPLE"
            spec_path = root / payload["operations"][0]["spec_path"]
            spec = json.loads(spec_path.read_text(encoding="utf-8"))
            for row in spec["rows"]:
                row["source_code"] = "SRC_SAMPLE"
            spec_path.write_text(json.dumps(spec), encoding="utf-8")
            evidence_path = root / payload["operations"][0]["evidence_receipt"]
            evidence = json.loads(evidence_path.read_text(encoding="utf-8"))
            digest = hashlib.sha256(source.read_bytes()).hexdigest()
            evidence["source_sha256"] = digest
            evidence_path.write_text(json.dumps(evidence), encoding="utf-8")
            payload["operations"][0]["source_sha256"] = digest
            registry = root / "data/master/sources.csv"
            registry.parent.mkdir(parents=True, exist_ok=True)
            registry.write_text(
                "id,code,source_type,title,publisher,market,document_date,external_reference,file_path,sha256,status,notes\\n"
                f'1,SRC_SAMPLE,brochure_pdf,Sample brochure,Dacia,PL,2026-12-27,,PDF/Broszury/DACIA JOGGER broszura 20251217.pdf,{digest},active,registered fixture\\n',
                encoding="utf-8",
            )
            manifest.write_text(json.dumps(payload), encoding="utf-8")
            result = validate_manifest(root, manifest)
            self.assertEqual(result["status"], "manifest_validated_no_import")
            self.assertFalse(result["writes_performed"])
            self.assertEqual(result["operations"][0]["source_path"], "PDF/Broszury/DACIA JOGGER broszura 20251217.pdf")


if __name__ == "__main__":
    unittest.main()
