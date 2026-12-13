from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.dkb_pdf_source_analysis import analyze_pages
from tools.pdf_extraction_reuse_guard import ReuseGuardError, inspect_reuse


class PdfAnalysisRunner:
    def __init__(self, fail_ocr_pages=(), fail_render_pages=(), fail_extraction_pages=(), extracted_text_by_page=None):
        self.fail_ocr_pages = set(fail_ocr_pages)
        self.fail_render_pages = set(fail_render_pages)
        self.fail_extraction_pages = set(fail_extraction_pages)
        self.extracted_text_by_page = extracted_text_by_page or {}

    def __call__(self, command, **kwargs):
        command = list(command)
        if command[0] in {"pdftotext", "pdfinfo", "pdftoppm"} and "-v" in command:
            name = command[0]
            return subprocess.CompletedProcess(command, 0, stdout="", stderr=f"{name} version 24.02.0")
        if command[0] == "tesseract" and command[1:] == ["--version"]:
            return subprocess.CompletedProcess(command, 0, stdout="tesseract 5.3.4", stderr="")
        if command[0] == "tesseract" and command[1:] == ["--list-langs"]:
            return subprocess.CompletedProcess(command, 0, stdout="List of available languages (2):\neng\npol\n", stderr="")
        if command[0] == "pdftotext":
            page = int(command[command.index("-f") + 1])
            if page in self.fail_extraction_pages:
                return subprocess.CompletedProcess(command, 1, stdout="", stderr="extraction failure")
            target = Path(command[-1])
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(self.extracted_text_by_page.get(page, "Equipment table\nFeature | Essential | Expression\n" + ("Extracted source text " * 8) if page == 1 else ""), encoding="utf-8")
            return subprocess.CompletedProcess(command, 0, stdout="", stderr="")
        if command[0] == "pdftoppm":
            page = int(command[command.index("-f") + 1])
            if page in self.fail_render_pages:
                return subprocess.CompletedProcess(command, 1, stdout="", stderr="render failure")
            target = Path(command[-1]).with_suffix(".png")
            target.write_bytes(b"fake-png")
            return subprocess.CompletedProcess(command, 0, stdout="", stderr="")
        if command[0] == "tesseract":
            image_path = Path(command[1])
            page = int(image_path.stem.split("-")[1])
            if page in self.fail_ocr_pages:
                return subprocess.CompletedProcess(command, 1, stdout="", stderr="ocr failure")
            return subprocess.CompletedProcess(command, 0, stdout="Recognized OCR text" if page == 1 else "", stderr="")
        raise AssertionError(f"Unexpected command: {command}")


class PdfSourceAnalysisTests(unittest.TestCase):
    def test_keeps_separate_per_page_outputs_including_empty_page(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "source.pdf"
            source.write_bytes(b"%PDF-fake")
            output = root / "output"
            manifest, status = analyze_pages(source, output, 1, 2, runner=PdfAnalysisRunner())

            self.assertEqual(status, 0)
            self.assertEqual(manifest["expected_page_count"], 2)
            self.assertEqual(manifest["extracted_page_count"], 2)
            self.assertEqual(manifest["rendered_page_count"], 2)
            self.assertEqual(manifest["ocr_page_count"], 2)
            self.assertTrue((output / "pages/page-001.png").is_file())
            self.assertTrue((output / "pages/page-001-extracted.txt").is_file())
            self.assertTrue((output / "pages/page-001-ocr.txt").is_file())
            self.assertIn("Feature | Essential | Expression", (output / "pages/page-001-extracted.txt").read_text(encoding="utf-8"))
            self.assertEqual((output / "pages/page-002-extracted.txt").read_text(encoding="utf-8"), "")
            self.assertEqual((output / "pages/page-002-ocr.txt").read_text(encoding="utf-8"), "")
            self.assertIn("both_text_outputs_empty", manifest["pages"][1]["warnings"])
            self.assertIn("ocr_suspiciously_short", manifest["pages"][0]["warnings"])
            self.assertEqual(manifest["ocr"]["languages"], ["pol", "eng"])
            self.assertEqual(manifest["ocr"]["version"], "tesseract 5.3.4")
            saved = json.loads((output / "analysis-manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(saved["schema_version"], 2)

    def test_normal_text_whitespace_does_not_trigger_control_warning(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "source.pdf"
            source.write_bytes(b"%PDF-fake")
            output = root / "output"
            manifest, status = analyze_pages(source, output, 1, 1, runner=PdfAnalysisRunner())

            self.assertEqual(status, 0)
            page = manifest["pages"][0]
            self.assertNotIn("unexpected_control_characters", page["warnings"])
            self.assertEqual(page["unexpected_control_characters"], {})

    def test_unexpected_control_characters_are_counted_without_mutating_text(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "source.pdf"
            source.write_bytes(b"%PDF-fake")
            output = root / "output"
            source_text = "Equipment table\nFeature | Essential | Expression\n" + ("Extracted source text " * 8) + "\x07\x07\x07"
            manifest, status = analyze_pages(
                source,
                output,
                1,
                1,
                runner=PdfAnalysisRunner(extracted_text_by_page={1: source_text}),
            )

            self.assertEqual(status, 0)
            page = manifest["pages"][0]
            self.assertIn("unexpected_control_characters", page["warnings"])
            self.assertEqual(page["unexpected_control_characters"], {"U+0007": 3})
            self.assertEqual((output / page["extracted_text_file"]).read_text(encoding="utf-8"), source_text)

    def test_ocr_failure_is_recorded_and_does_not_drop_page_files(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "source.pdf"
            source.write_bytes(b"%PDF-fake")
            output = root / "output"
            manifest, status = analyze_pages(
                source, output, 1, 1, runner=PdfAnalysisRunner(fail_ocr_pages={1})
            )

            self.assertEqual(status, 1)
            page = manifest["pages"][0]
            self.assertEqual(page["ocr_status"], "failed")
            self.assertTrue((output / page["ocr_text_file"]).is_file())
            self.assertTrue((output / page["ocr_stderr_file"]).is_file())
            self.assertIn("page 1: OCR", manifest["failed_operations"])

    def test_render_failure_is_recorded_and_ocr_is_explicitly_skipped(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "source.pdf"
            source.write_bytes(b"%PDF-fake")
            output = root / "output"
            manifest, status = analyze_pages(
                source, output, 1, 1, runner=PdfAnalysisRunner(fail_render_pages={1})
            )

            self.assertEqual(status, 1)
            page = manifest["pages"][0]
            self.assertEqual(page["render_status"], "failed")
            self.assertEqual(page["ocr_status"], "skipped_no_image")
            self.assertFalse(manifest["page_count_complete"])
            self.assertTrue((output / page["ocr_text_file"]).is_file())
            self.assertTrue((output / page["render_stderr_file"]).is_file())

    def test_extraction_failure_is_recorded_and_keeps_empty_text_file(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "source.pdf"
            source.write_bytes(b"%PDF-fake")
            output = root / "output"
            manifest, status = analyze_pages(
                source, output, 1, 1, runner=PdfAnalysisRunner(fail_extraction_pages={1})
            )

            self.assertEqual(status, 1)
            page = manifest["pages"][0]
            self.assertEqual(page["extraction_status"], "failed")
            self.assertTrue((output / page["extracted_text_file"]).is_file())
            self.assertTrue((output / page["extraction_stderr_file"]).is_file())
            self.assertIn("page 1: text extraction", manifest["failed_operations"])


    def test_stepway_inventory_does_not_repeat_extraction_on_every_main_push(self):
        workflow = (
            Path(__file__).resolve().parents[1]
            / ".github/workflows/sandero-stepway-brochure-inventory.yml"
        ).read_text(encoding="utf-8")
        self.assertNotIn("\n  push:\n", workflow)
        pull_request_block = workflow.split("  pull_request:", 1)[1].split(
            "  workflow_dispatch:", 1
        )[0]
        self.assertIn(
            '      - "PDF/Broszury/DACIA SANDERO STEPWAY broszura 20260202.pdf"',
            pull_request_block,
        )
        self.assertNotIn("tools/pdf_candidate_ledger.py", pull_request_block)
        self.assertNotIn("project/sources/sandero-stepway-brochure-20260202.json", pull_request_block)
        self.assertNotIn("sandero-stepway-brochure-inventory.yml", pull_request_block)
        self.assertIn("refresh_reason:", workflow)
        self.assertIn("required: true", workflow)
        self.assertIn('"refresh_reason": os.environ.get("REFRESH_REASON") or None', workflow)


class PdfExtractionReuseGuardTests(unittest.TestCase):
    def setUp(self):
        self.digest = "a" * 64
        self.ledger = {
            "sources": [
                {
                    "source_code": "src_test_brochure",
                    "source_sha256": self.digest,
                    "declared_pages": 4,
                }
            ],
            "candidates": [
                {"source_code": "src_test_brochure", "source_sha256": self.digest, "page": page}
                for page in (1, 2, 3, 4)
            ],
        }

    def test_blocks_pages_already_extracted_for_same_source_hash(self):
        result = inspect_reuse(self.ledger, self.digest, 2, 3)
        self.assertEqual(result["decision"], "block")
        self.assertEqual(result["overlap_pages"], [2, 3])

    def test_allows_a_different_source_revision(self):
        result = inspect_reuse(self.ledger, "b" * 64, 1, 2)
        self.assertEqual(result["decision"], "allow")
        self.assertEqual(result["overlap_pages"], [])

    def test_allows_pages_without_candidate_evidence(self):
        self.ledger["candidates"] = [
            item for item in self.ledger["candidates"] if item["page"] != 4
        ]
        result = inspect_reuse(self.ledger, self.digest, 4, 4)
        self.assertEqual(result["decision"], "allow")
        self.assertEqual(result["overlap_pages"], [])

    def test_allows_duplicate_page_only_with_specific_refresh_reason(self):
        result = inspect_reuse(
            self.ledger, self.digest, 2, 3,
            "OCR output was incomplete and requires a documented refresh",
        )
        self.assertEqual(result["decision"], "allow_with_documented_refresh")

    def test_rejects_malformed_hash_and_out_of_range_pages(self):
        with self.assertRaises(ReuseGuardError):
            inspect_reuse(self.ledger, "not-a-hash", 1, 1)
        with self.assertRaises(ReuseGuardError):
            inspect_reuse(self.ledger, self.digest, 4, 5)

    def test_canonical_stepway_brochure_pages_are_blocked_as_already_extracted(self):
        ledger_path = ROOT / "data/reporting/official_dacia_pdf_candidate_ledger.json"
        ledger = json.loads(ledger_path.read_text(encoding="utf-8"))
        result = inspect_reuse(
            ledger,
            "800e6e6df78e55e9fd3ac270dd5df26447c82830c92ced112ee83c3b44595d48",
            1,
            21,
        )
        self.assertEqual(result["decision"], "block")
        self.assertEqual(result["overlap_pages"], list(range(1, 22)))


if __name__ == "__main__":
    unittest.main()
