from __future__ import annotations

import hashlib
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools import sandero_brochure_render_only as render


class RenderOnlyTests(unittest.TestCase):
    def _source(self, root: Path) -> Path:
        source = root / render.SOURCE_PATH
        source.parent.mkdir(parents=True)
        source.write_bytes(b"registered-source-bytes")
        return source

    def test_renders_only_fixed_outstanding_pages_and_writes_receipt(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = self._source(root)
            output = root / "out"
            commands = []

            def runner(command, **kwargs):
                commands.append(list(command))
                if command[0] == "pdfinfo":
                    return subprocess.CompletedProcess(command, 0, stdout="Pages:           21\n", stderr="")
                if command[0] == "pdftoppm" and "-v" in command:
                    return subprocess.CompletedProcess(command, 0, stdout="", stderr="pdftoppm version 24.02.0")
                Path(command[-1]).with_suffix(".png").write_bytes(b"rendered-page")
                return subprocess.CompletedProcess(command, 0, stdout="", stderr="")

            with patch.object(render, "SOURCE_PATH", source.as_posix()), patch.object(
                render, "SOURCE_SHA256", hashlib.sha256(source.read_bytes()).hexdigest()
            ):
                manifest = render.render_selected_pages(source, output, runner=runner)

            self.assertEqual(manifest["operation"]["rendered_pages"], list(render.RENDER_PAGES))
            self.assertEqual(manifest["operation"]["excluded_prior_review_pages"], list(render.EXCLUDED_PRIOR_REVIEW_PAGES))
            self.assertEqual(len(manifest["pages"]), 15)
            self.assertFalse(manifest["operation"]["text_extraction_performed"])
            self.assertFalse(manifest["operation"]["ocr_performed"])
            self.assertEqual(sum(1 for c in commands if c[0] == "pdftoppm" and "-f" in c), 15)
            self.assertFalse(any(c[0] == "pdftotext" or c[0] == "tesseract" for c in commands))
            saved = json.loads((output / "render-manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(saved["pages"][0]["image_sha256"], hashlib.sha256(b"rendered-page").hexdigest())

    def test_rejects_unregistered_source_path(self):
        with tempfile.TemporaryDirectory() as temporary:
            source = Path(temporary) / "other.pdf"
            source.write_bytes(b"%PDF-")
            with self.assertRaises(render.RenderOnlyError):
                render.render_selected_pages(source, Path(temporary) / "out", runner=lambda *a, **k: self.fail("runner must not execute"))

    def test_rejects_source_hash_mismatch(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = self._source(root)
            with patch.object(render, "SOURCE_PATH", source.as_posix()):
                with self.assertRaisesRegex(render.RenderOnlyError, "SHA-256 mismatch"):
                    render.render_selected_pages(source, root / "out", runner=lambda *a, **k: self.fail("runner must not execute"))

    def test_rejects_unexpected_page_count(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = self._source(root)
            with patch.object(render, "SOURCE_PATH", source.as_posix()), patch.object(
                render, "SOURCE_SHA256", hashlib.sha256(source.read_bytes()).hexdigest()
            ):
                def runner(command, **kwargs):
                    if command[0] == "pdfinfo":
                        return subprocess.CompletedProcess(command, 0, stdout="Pages: 22\n", stderr="")
                    self.fail("renderer must not execute after page-count mismatch")
                with self.assertRaisesRegex(render.RenderOnlyError, "exactly 21 pages"):
                    render.render_selected_pages(source, root / "out", runner=runner)


if __name__ == "__main__":
    unittest.main()
