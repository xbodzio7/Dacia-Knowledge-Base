from __future__ import annotations

import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from dkb_ae_import_manifest_builder import ManifestBuildError, build_manifest


class ImportManifestBuilderTests(unittest.TestCase):
    def _fixture(self, temporary: str) -> tuple[Path, Path, Path]:
        root = Path(temporary)
        package = "sample_import_package"
        package_root = root / "project" / "packages" / package
        (package_root / "proposed_import_specs").mkdir(parents=True)
        (package_root / "evidence").mkdir()
        (root / "PDF" / "Cenniki").mkdir(parents=True)
        source = root / "PDF" / "Cenniki" / "sample.pdf"
        source.write_bytes(b"immutable current cennik")
        digest = hashlib.sha256(source.read_bytes()).hexdigest()

        spec = package_root / "proposed_import_specs" / "values.json"
        spec.write_text(json.dumps({
            "version": 1,
            "kind": "configuration_attribute_values",
            "id_start": 1,
            "attribute_code": "sample_attribute",
            "attribute_contract": {"data_type": "text", "unit": "", "status": "confirmed"},
            "observation_date": "2026-12-20",
            "fuel_type_code": "",
            "source_page": 7,
            "source_section": "Sample technical table",
            "notes_template": "Page {page}; section {section}; source: {source_text}",
            "rows": [
                {"configuration_code": "CFG_B", "source_code": "SRC_SAMPLE", "value": "B", "source_text": "B"},
                {"configuration_code": "CFG_A", "source_code": "SRC_SAMPLE", "value": "A", "source_text": "A"},
            ],
        }), encoding="utf-8")

        evidence = package_root / "evidence" / "page-review.json"
        evidence.write_text(json.dumps({
            "source_code": "SRC_SAMPLE",
            "source_sha256": digest,
            "pages": [{"page": 7, "disposition": "reviewed"}],
        }), encoding="utf-8")

        plan = package_root / "import-plan.json"
        plan.write_text(json.dumps({
            "version": 1,
            "package_id": package,
            "operations": [{
                "id": "page7_values",
                "importer_type": "configuration_values",
                "spec_path": spec.relative_to(root).as_posix(),
                "source_path": "PDF/Cenniki/sample.pdf",
                "evidence_receipt": evidence.relative_to(root).as_posix(),
                "page_numbers": [7],
                "natural_key_fields": ["configuration_code", "attribute_code", "source_code"],
            }],
        }), encoding="utf-8")
        return root, plan, evidence

    def test_builds_canonical_manifest_fields_from_spec_and_source(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root, plan, _ = self._fixture(temporary)
            result = build_manifest(root, plan)
            manifest_path = root / result["manifest_path"]
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            operation = manifest["operations"][0]
            self.assertEqual(result["status"], "manifest_built_and_validated_no_import")
            self.assertFalse(result["writes_performed"])
            self.assertEqual(operation["configuration_codes"], ["CFG_A", "CFG_B"])
            self.assertEqual(operation["source_code"], "SRC_SAMPLE")
            self.assertEqual(operation["target_tables"], ["data/master/configuration_attribute_values.csv"])
            self.assertEqual(len(operation["source_sha256"]), 64)

    def test_rejects_evidence_receipt_with_wrong_source_hash(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root, plan, evidence = self._fixture(temporary)
            receipt = json.loads(evidence.read_text(encoding="utf-8"))
            receipt["source_sha256"] = "0" * 64
            evidence.write_text(json.dumps(receipt), encoding="utf-8")
            with self.assertRaisesRegex(ManifestBuildError, "evidence receipt source identity/hash mismatch"):
                build_manifest(root, plan)
            self.assertFalse((plan.parent / "import-manifest.json").exists())

    def test_refuses_to_overwrite_existing_manifest(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root, plan, _ = self._fixture(temporary)
            output = plan.parent / "import-manifest.json"
            output.write_text("owner-reviewed existing manifest", encoding="utf-8")
            with self.assertRaisesRegex(ManifestBuildError, "refusing to overwrite"):
                build_manifest(root, plan, output)
            self.assertEqual(output.read_text(encoding="utf-8"), "owner-reviewed existing manifest")


if __name__ == "__main__":
    unittest.main()
