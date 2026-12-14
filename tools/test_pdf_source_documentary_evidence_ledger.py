from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from tools.pdf_source_documentary_evidence_ledger import (
    DocumentaryLedgerError,
    validate_ledger,
)


class DocumentaryEvidenceLedgerTests(unittest.TestCase):
    def setUp(self):
        self.digest = "a" * 64
        self.source_csv = (
            "id,code,source_type,title,document_date,file_path,sha256\n"
            f"1,source,configuration_pdf,Source,2026-01-01,PDF/source.pdf,{self.digest}\n"
            "2,remote,configuration_pdf,Remote,2026-01-02,https://example.test/remote.pdf,\n"
        )
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root / "reports").mkdir()
        (self.root / "reports" / "audit.md").write_text("audit", encoding="utf-8")
        self.ledger = {
            "version": 1,
            "kind": "pdf_source_documentary_evidence_ledger",
            "scope": {
                "basis": "no_standardized_page_receipt_source_codes",
                "source_codes": ["source", "remote"],
                "source_count": 2,
            },
            "sources": [
                {
                    "source_code": "source",
                    "source_sha256": self.digest,
                    "file_path": "PDF/source.pdf",
                    "evidence_class": "page_by_page_review_claim",
                    "artifacts": ["reports/audit.md"],
                    "declared_reviewed_pages": [1, 2],
                    "page_text_hashes": None,
                    "page_render_hashes": None,
                },
                {
                    "source_code": "remote",
                    "source_sha256": None,
                    "file_path": "https://example.test/remote.pdf",
                    "evidence_class": "documentary_full_document_review_claim",
                    "artifacts": ["reports/audit.md"],
                    "declared_reviewed_pages": None,
                    "page_text_hashes": False,
                    "page_render_hashes": False,
                },
            ],
        }

    def tearDown(self):
        self.temp.cleanup()

    def test_accepts_complete_registry_and_explicit_missing_hash(self):
        result = validate_ledger(self.ledger, self.source_csv, self.root)
        self.assertEqual(result["registered_pdf_sources"], 2)
        self.assertEqual(result["entries_with_explicit_page_lists"], 1)
        self.assertEqual(result["sources_without_sha256"], 1)

    def test_rejects_duplicate_source_code(self):
        self.ledger["sources"].append(dict(self.ledger["sources"][0]))
        with self.assertRaisesRegex(DocumentaryLedgerError, "duplicate source_code"):
            validate_ledger(self.ledger, self.source_csv, self.root)

    def test_rejects_source_hash_mismatch(self):
        self.ledger["sources"][0]["source_sha256"] = "b" * 64
        with self.assertRaisesRegex(DocumentaryLedgerError, "SHA-256 identity mismatch"):
            validate_ledger(self.ledger, self.source_csv, self.root)

    def test_rejects_omitted_in_scope_source(self):
        self.ledger["sources"].pop()
        with self.assertRaisesRegex(DocumentaryLedgerError, "do not match declared source scope"):
            validate_ledger(self.ledger, self.source_csv, self.root)

    def test_rejects_out_of_scope_source(self):
        self.ledger["scope"]["source_codes"] = ["source"]
        self.ledger["scope"]["source_count"] = 1
        with self.assertRaisesRegex(DocumentaryLedgerError, "out_of_scope"):
            validate_ledger(self.ledger, self.source_csv, self.root)

    def test_rejects_missing_evidence_artifact(self):
        self.ledger["sources"][0]["artifacts"] = ["reports/missing.md"]
        with self.assertRaisesRegex(DocumentaryLedgerError, "artifact is missing"):
            validate_ledger(self.ledger, self.source_csv, self.root)

    def test_rejects_invalid_page_sequence(self):
        self.ledger["sources"][0]["declared_reviewed_pages"] = [2, 1, 1]
        with self.assertRaisesRegex(DocumentaryLedgerError, "invalid declared reviewed page list"):
            validate_ledger(self.ledger, self.source_csv, self.root)

    def test_rejects_unsupported_evidence_class(self):
        self.ledger["sources"][0]["evidence_class"] = "verified_page_receipt"
        with self.assertRaisesRegex(DocumentaryLedgerError, "unsupported evidence class"):
            validate_ledger(self.ledger, self.source_csv, self.root)
    def test_accepts_source_page_reference_without_claiming_full_page_review(self):
        self.ledger["sources"][0]["source_page_references"] = [
            {
                "page": 3,
                "reference_type": "import_spec_page",
                "artifacts": ["reports/audit.md"],
                "notes": "Existing import specification cites physical page 3.",
            }
        ]
        result = validate_ledger(self.ledger, self.source_csv, self.root)
        self.assertEqual(result["entries_with_explicit_page_lists"], 1)
        self.assertEqual(result["entries_with_source_page_references"], 1)
        self.assertEqual(result["source_page_reference_records"], 1)

    def test_rejects_invalid_source_page_reference_number(self):
        self.ledger["sources"][0]["source_page_references"] = [
            {
                "page": 0,
                "reference_type": "import_spec_page",
                "artifacts": ["reports/audit.md"],
                "notes": "Invalid page.",
            }
        ]
        with self.assertRaisesRegex(DocumentaryLedgerError, "invalid source page number"):
            validate_ledger(self.ledger, self.source_csv, self.root)

    def test_rejects_source_page_reference_to_unlisted_artifact(self):
        self.ledger["sources"][0]["source_page_references"] = [
            {
                "page": 3,
                "reference_type": "import_spec_page",
                "artifacts": ["reports/not-listed.md"],
                "notes": "Artifact must be declared by the source entry.",
            }
        ]
        with self.assertRaisesRegex(DocumentaryLedgerError, "artifact is not declared"):
            validate_ledger(self.ledger, self.source_csv, self.root)

    def _add_valid_page_operation_receipt(self):
        receipt_path = "reports/receipt.json"
        receipt = {
            "version": 1,
            "kind": "pdf_page_operation_receipt",
            "receipt_status": "verified_from_retained_workflow_artifact",
            "source": {
                "source_code": "source",
                "sha256": self.digest,
                "file_path": "PDF/source.pdf",
                "page_count": 2,
            },
            "operation": {
                "outputs": {
                    "pages": [
                        {
                            "page": page,
                            "text_file": "page-" + str(page) + ".txt",
                            "text_sha256": "b" * 64,
                            "render_file": "page-" + str(page) + ".png",
                            "render_sha256": "c" * 64,
                        }
                        for page in (1, 2)
                    ]
                }
            },
            "execution": {
                "workflow_run_id": 123,
                "workflow_job_id": 456,
                "artifact": {
                    "id": 789,
                    "zip_sha256": "d" * 64,
                    "archive_status": "not_archived_in_repository",
                },
            },
            "verification": {
                "source_pdf_sha256_matches_registry": True,
                "all_pages_have_text_and_render_hashes": True,
                "outputs_permanently_archived": False,
            },
        }
        (self.root / receipt_path).write_text(
            json.dumps(receipt), encoding="utf-8"
        )
        self.ledger["sources"][0]["evidence_class"] = "page_operation_receipt"
        self.ledger["sources"][0]["artifacts"].append(receipt_path)
        self.ledger["sources"][0]["page_operation_receipts"] = [receipt_path]
        return receipt

    def test_accepts_source_bound_page_operation_receipt(self):
        self._add_valid_page_operation_receipt()
        result = validate_ledger(self.ledger, self.source_csv, self.root)
        self.assertEqual(result["entries_with_page_operation_receipts"], 1)

    def test_rejects_page_operation_receipt_source_identity_mismatch(self):
        receipt = self._add_valid_page_operation_receipt()
        receipt["source"]["sha256"] = "e" * 64
        (self.root / "reports" / "receipt.json").write_text(
            json.dumps(receipt), encoding="utf-8"
        )
        with self.assertRaisesRegex(
            DocumentaryLedgerError, "receipt source identity mismatch"
        ):
            validate_ledger(self.ledger, self.source_csv, self.root)

    def test_rejects_page_operation_receipt_incomplete_page_hashes(self):
        receipt = self._add_valid_page_operation_receipt()
        receipt["operation"]["outputs"]["pages"].pop()
        (self.root / "reports" / "receipt.json").write_text(
            json.dumps(receipt), encoding="utf-8"
        )
        with self.assertRaisesRegex(
            DocumentaryLedgerError, "page inventory is invalid"
        ):
            validate_ledger(self.ledger, self.source_csv, self.root)

if __name__ == "__main__":
    unittest.main()
