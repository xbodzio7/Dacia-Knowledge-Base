from __future__ import annotations

import unittest

from tools.pdf_source_coverage_audit import CoverageAuditError, build_coverage_audit


class PdfSourceCoverageAuditTests(unittest.TestCase):
    def setUp(self):
        self.digest = "a" * 64
        self.sources = (
            "id,code,source_type,title,document_date,file_path,sha256\n"
            f'1,brochure,brochure_pdf,Brochure,2026-01-01,PDF/Broszury/a.pdf,{self.digest}\n'
            f'2,cfg,configuration_pdf,Config,2026-01-02,PDF/Konfiguratory/cfg/cfg.pdf,{self.digest}\n'
            '3,remote,configuration_pdf,Remote,2026-01-03,https://example.test/remote.pdf,\n'
        )
        self.ledger = {
            "sources": [{
                "source_code": "brochure",
                "source_sha256": self.digest,
                "declared_pages": 2,
                "candidate_count": 1,
                "backend_page_counts": {"pdftotext-layout": 2},
            }],
            "candidates": [{
                "source_code": "brochure",
                "source_sha256": self.digest,
                "page": 1,
            }],
        }
        self.inventory = (
            "configuration_code,family,page,text_chars,render_ok,sections,text_sha256,render_sha256\n"
            f"cfg,cfg,1,100,true,summary,{self.digest},{'b' * 64}\n"
            f"cfg,cfg,2,0,true,summary,{'c' * 64},{'d' * 64}\n"
        )

    def test_distinguishes_candidate_and_page_inventory_receipts(self):
        result = build_coverage_audit(
            self.sources, self.ledger, self.inventory,
            ["PDF/Broszury/a.pdf", "PDF/Konfiguratory/cfg/cfg.pdf", "PDF/unregistered.pdf"],
        )
        by_code = {item["source_code"]: item for item in result["sources"]}
        self.assertEqual(by_code["brochure"]["page_evidence_status"], "candidate_evidence_only")
        self.assertEqual(by_code["brochure"]["page_evidence"]["candidate_pages"], [1])
        self.assertEqual(by_code["cfg"]["page_evidence_status"], "text_and_render_inventory")
        self.assertEqual(by_code["cfg"]["page_evidence"]["pages"], [1, 2])
        self.assertEqual(by_code["remote"]["hash_status"], "missing_sha256")
        self.assertEqual(result["summary"]["tracked_pdf_files_without_source_registry_row"], 1)

    def test_missing_candidate_is_not_marked_as_processed(self):
        ledger = {"sources": [], "candidates": []}
        result = build_coverage_audit(
            self.sources, ledger, self.inventory,
            ["PDF/Broszury/a.pdf", "PDF/Konfiguratory/cfg/cfg.pdf"],
        )
        by_code = {item["source_code"]: item for item in result["sources"]}
        self.assertEqual(by_code["brochure"]["page_evidence_status"], "no_standardized_page_receipt_found")

    def test_rejects_candidate_source_hash_mismatch(self):
        ledger = {
            "sources": [{
                "source_code": "brochure",
                "source_sha256": "e" * 64,
                "declared_pages": 2,
            }],
            "candidates": [],
        }
        with self.assertRaisesRegex(CoverageAuditError, "identity mismatch"):
            build_coverage_audit(self.sources, ledger, self.inventory, [])

    def test_rejects_invalid_page_inventory_digest(self):
        inventory = self.inventory.replace("b" * 64, "invalid")
        with self.assertRaisesRegex(CoverageAuditError, "invalid text/render digest"):
            build_coverage_audit(self.sources, self.ledger, inventory, [])

    def test_reconciles_native_configurator_ledger_by_source_code_and_hash(self):
        native = {
            "review_status": "partial_review",
            "visual_review_status": "all_pages_rendered",
            "documents": [{
                "source_code": "cfg",
                "sha256": self.digest,
                "pages": 2,
                "pages_ledger": [
                    {"page": 1, "text_sha256": self.digest, "render_sha256": "b" * 64, "render_ok": True},
                    {"page": 2, "text_sha256": self.digest, "render_sha256": "c" * 64, "render_ok": True},
                ],
            }],
        }
        result = build_coverage_audit(
            self.sources, {"sources": [], "candidates": []}, self.inventory,
            ["PDF/Konfiguratory/cfg/cfg.pdf"], native_page_ledger=native,
        )
        cfg = next(item for item in result["sources"] if item["source_code"] == "cfg")
        self.assertEqual(cfg["page_evidence"]["kind"], "native_configurator_page_ledger")
        self.assertEqual(cfg["page_evidence"]["pages"], [1, 2])

    def test_rejects_native_page_ledger_source_hash_mismatch(self):
        native = {
            "documents": [{
                "source_code": "cfg",
                "sha256": "e" * 64,
                "pages": 1,
                "pages_ledger": [{"page": 1, "text_sha256": self.digest, "render_sha256": self.digest}],
            }],
        }
        with self.assertRaisesRegex(CoverageAuditError, "native page-ledger source identity mismatch"):
            build_coverage_audit(
                self.sources, {"sources": [], "candidates": []}, self.inventory, [],
                native_page_ledger=native,
            )

    def test_reconciles_spring_brochure_inventory_without_candidate_ledger_entry(self):
        spring_report = {
            "sources": [{
                "source_code": "src_pl_spring_brochure_20260219",
                "sha256": self.digest,
                "pages": 22,
            }],
            "scope": {"brochure_page_inventory": "spring-page-inventory.md"},
            "closure_checks": {"all_22_brochure_pages_have_rendered_page_inventory": True},
            "status": "complete",
        }
        sources = self.sources.replace(
            "3,remote,configuration_pdf,Remote,2026-01-03,https://example.test/remote.pdf,\n",
            "3,src_pl_spring_brochure_20260219,brochure_pdf,Spring,2026-02-19,PDF/Broszury/Spring.pdf," + self.digest + "\n",
        )
        result = build_coverage_audit(
            sources, {"sources": [], "candidates": []}, self.inventory, [],
            spring_brochure_report=spring_report,
        )
        spring = next(item for item in result["sources"] if item["source_code"] == "src_pl_spring_brochure_20260219")
        self.assertEqual(
            spring["page_evidence_status"],
            "rendered_page_inventory_and_source_to_master_reconciliation",
        )

    def test_rejects_candidate_source_absent_from_registry(self):
        ledger = {
            "sources": [{"source_code": "orphan", "source_sha256": self.digest, "declared_pages": 1, "candidate_count": 0}],
            "candidates": [],
        }
        with self.assertRaisesRegex(CoverageAuditError, "absent from source registry"):
            build_coverage_audit(self.sources, ledger, self.inventory, [])

    def test_rejects_noncontiguous_page_inventory(self):
        inventory = self.inventory.replace("cfg,cfg,2,", "cfg,cfg,3,")
        with self.assertRaisesRegex(CoverageAuditError, "contiguous 1-based sequence"):
            build_coverage_audit(self.sources, self.ledger, inventory, [])

    def test_rejects_duplicate_candidate_ledger_source_code(self):
        ledger = {
            "sources": [
                {"source_code": "brochure", "source_sha256": self.digest},
                {"source_code": "brochure", "source_sha256": self.digest},
            ],
            "candidates": [],
        }
        with self.assertRaisesRegex(CoverageAuditError, "duplicate source_code"):
            build_coverage_audit(self.sources, ledger, self.inventory, [])


if __name__ == "__main__":
    unittest.main()
