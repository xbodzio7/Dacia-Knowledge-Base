from __future__ import annotations

import hashlib
import io
import json
import zipfile
import unittest

from tools.dkb_ae_trusted_result_intake import (
    IntakeError,
    safe_zip,
    verify_result_receipt,
)


class TrustedResultIntakeTests(unittest.TestCase):
    def _fixture(self):
        page = b"retained official evidence"
        digest = hashlib.sha256(page).hexdigest()
        candidate = {
            "kind": "dkb_ollama_semantic_candidates",
            "source": {"source_code": "src_test", "source_sha256": "a" * 64, "page": 1},
            "input_text_sha256": digest,
            "candidates": [{"value": "test"}],
            "safety": {"candidate_only": True, "master_data_mutated": False},
        }
        raw = json.dumps(candidate, sort_keys=True).encode("utf-8")
        manifest = {
            "source_code": "src_test",
            "source_sha256": "a" * 64,
            "source_path": "PDF/Cenniki/test.pdf",
            "document_date": "2026-12-01",
            "market": "PL",
            "page_count": 1,
            "provenance_receipt_sha256": "b" * 64,
            "origin_artifact_id": 321,
            "artifact_sha256": "c" * 64,
        }
        task = {"pages": [1]}
        receipt = {
            "schema_version": 1,
            "kind": "dkb_ae_local_candidate_transport_receipt",
            "repository": "xbodzio7/Dacia-Knowledge-Base",
            "task_id": "unit-test-task",
            "origin_run_id": 456,
            "origin_run_sha": "d" * 40,
            "origin_artifact_id": 654,
            "origin_artifact_digest": "sha256:" + "e" * 64,
            "source_code": "src_test",
            "source_sha256": "a" * 64,
            "source_path": manifest["source_path"],
            "document_date": manifest["document_date"],
            "market": "PL",
            "page_count": 1,
            "source_provenance_receipt_sha256": manifest["provenance_receipt_sha256"],
            "source_page_text_files": [{
                "file": "page-01.txt", "size_bytes": len(page), "sha256": digest,
            }],
            "source_origin_artifact_id": 321,
            "source_origin_artifact_digest": "sha256:" + "c" * 64,
            "processed_pages": [1],
            "candidate_files": [{
                "path": "page-01.candidates.json",
                "size_bytes": len(raw),
                "sha256": hashlib.sha256(raw).hexdigest(),
            }],
            "candidate_count": 1,
            "worker_status": "completed",
            "master_data_mutated": False,
            "import_specs_created": False,
            "review_required": True,
        }
        receipt["receipt_sha256"] = hashlib.sha256(json.dumps(
            receipt, ensure_ascii=False, sort_keys=True, separators=(",", ":")
        ).encode("utf-8")).hexdigest()
        source_receipt = {"page_text_files": receipt["source_page_text_files"]}
        return receipt, task, manifest, {"candidates/page-01.candidates.json": raw}, {"page-01.txt": page}, source_receipt

    def test_safe_zip_rejects_traversal(self):
        data = io.BytesIO()
        with zipfile.ZipFile(data, "w") as archive:
            archive.writestr("../outside.txt", "unsafe")
        with self.assertRaises(IntakeError):
            safe_zip(data.getvalue())

    def test_safe_zip_accepts_regular_members(self):
        data = io.BytesIO()
        with zipfile.ZipFile(data, "w") as archive:
            archive.writestr("input/page-text/page-01.txt", "evidence")
        self.assertEqual(
            safe_zip(data.getvalue())["input/page-text/page-01.txt"],
            b"evidence",
        )

    def test_result_receipt_and_candidate_inventory_are_verified(self):
        receipt, task, manifest, files, pages, source = self._fixture()
        parsed = verify_result_receipt(receipt, "unit-test-task", task, manifest, files, pages, source)
        self.assertEqual([page for page, _ in parsed], [1])

    def test_result_receipt_rejects_candidate_digest_mismatch(self):
        receipt, task, manifest, files, pages, source = self._fixture()
        files["candidates/page-01.candidates.json"] += b" "
        with self.assertRaisesRegex(IntakeError, "SHA-256"):
            verify_result_receipt(receipt, "unit-test-task", task, manifest, files, pages, source)

    def test_result_receipt_rejects_unexpected_candidate_file(self):
        receipt, task, manifest, files, pages, source = self._fixture()
        files["candidates/page-02.candidates.json"] = b"{}"
        with self.assertRaisesRegex(IntakeError, "unlisted"):
            verify_result_receipt(receipt, "unit-test-task", task, manifest, files, pages, source)


if __name__ == "__main__":
    unittest.main()
