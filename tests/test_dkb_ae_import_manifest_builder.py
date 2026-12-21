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

        with tempfile.TemporaryDirectory() as temporary:
            root, plan, evidence_path = self._fixture(temporary)
            source_digest = hashlib.sha256((root / "PDF/Cenniki/sample.pdf").read_bytes()).hexdigest()
            page_text = b"Reviewed Ollama page text with exact source evidence."
            page_hash = hashlib.sha256(page_text).hexdigest()
            receipt_path = "data/source_intake/verified_input_bundle_receipts/sample_artifact_456.json"
            receipt = {
                "schema_version": 1,
                "kind": "dkb_verified_source_text_artifact_receipt",
                "repository": "xbodzio7/Dacia-Knowledge-Base",
                "origin_workflow_run_id": 123,
                "origin_workflow_run_sha": "c" * 40,
                "origin_artifact_id": 456,
                "origin_artifact_name": "sample-source-text-audit",
                "origin_artifact_digest": "sha256:" + "a" * 64,
                "origin_archive_size_bytes": 1000,
                "source_code": "SRC_SAMPLE",
                "source_sha256": source_digest,
                "source_path": "PDF/Cenniki/sample.pdf",
                "document_date": "2026-12-20",
                "market": "PL",
                "page_count": 8,
                "page_text_files": [
                    {"file": f"page-{number:02d}.txt", "size_bytes": 1, "sha256": "d" * 64}
                    for number in range(1, 9)
                ],
                "verified_at_utc": "2026-12-21T00:00:00+00:00",
                "verification": {
                    "origin_run_completed_successfully": True,
                    "origin_run_on_main": True,
                    "artifact_belongs_to_exact_run": True,
                    "downloaded_zip_matches_github_api_sha256": True,
                    "zip_paths_safe_and_unique": True,
                    "capture_manifest_matches_registered_source": True,
                    "all_retained_page_text_files_present_and_hashed": True,
                },
            }
            receipt["page_text_files"][6] = {
                "file": "page-07.txt", "size_bytes": len(page_text), "sha256": page_hash
            }
            canonical = json.dumps(receipt, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
            receipt["receipt_sha256"] = hashlib.sha256(canonical).hexdigest()
            canonical_receipt_path = root / receipt_path
            canonical_receipt_path.parent.mkdir(parents=True)
            canonical_receipt_path.write_text(json.dumps(receipt, indent=2), encoding="utf-8")
            source_registry = root / "data/master/sources.csv"
            source_registry.parent.mkdir(parents=True)
            source_registry.write_text(
                "id,code,source_type,title,publisher,market,document_date,external_reference,file_path,sha256,status,notes"
                + chr(10)
                + f"1,SRC_SAMPLE,configuration_pdf,Sample source,Dacia,PL,2026-12-20,,PDF/Cenniki/sample.pdf,{source_digest},active,"
                + chr(10),
                encoding="utf-8",
            )
            evidence = {
                "source_code": "SRC_SAMPLE",
                "source_sha256": source_digest,
                "source_path": "PDF/Cenniki/sample.pdf",
                "document_date": "2026-12-20",
                "market": "PL",
                "page_count": 8,
                "candidate_origin": "ollama_semantic_extraction",
                "artifact_provenance_receipt": receipt_path,
                "provenance_receipt_sha256": receipt["receipt_sha256"],
                "origin_artifact_id": 456,
                "origin_artifact_sha256": "a" * 64,
                "pages": [{
                    "page": 7,
                    "disposition": "reviewed",
                    "page_text_sha256": page_hash,
                    "page_text_size_bytes": len(page_text),
                }],
            }
            evidence_path.write_text(json.dumps(evidence), encoding="utf-8")
            result = build_manifest(root, plan)
            manifest_path = root / result["manifest_path"]
            built = json.loads(manifest_path.read_text(encoding="utf-8"))
            built_operation = built["operations"][0]
            self.assertEqual(built_operation["candidate_origin"], "ollama_semantic_extraction")
            self.assertEqual(built_operation["artifact_provenance_receipt"], receipt_path)
            self.assertEqual(built_operation["provenance_receipt_sha256"], receipt["receipt_sha256"])

            missing_receipt_evidence = dict(evidence)
            missing_receipt_evidence.pop("artifact_provenance_receipt")
            missing_receipt_evidence.pop("provenance_receipt_sha256")
            evidence_path.write_text(json.dumps(missing_receipt_evidence), encoding="utf-8")
            manifest_path.unlink()
            with self.assertRaisesRegex(ManifestBuildError, "Ollama evidence requires a canonical artifact provenance receipt"):
                build_manifest(root, plan)
            self.assertFalse(manifest_path.exists())

            evidence["pages"][0]["page_text_sha256"] = "0" * 64
            evidence_path.write_text(json.dumps(evidence), encoding="utf-8")
            manifest_path.unlink()
            with self.assertRaisesRegex(ValueError, "page-07.txt hash does not match trusted source-artifact receipt"):
                build_manifest(root, plan)
            self.assertFalse(manifest_path.exists())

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
