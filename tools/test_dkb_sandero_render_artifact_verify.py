from __future__ import annotations

import hashlib
import json
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

from tools import dkb_sandero_render_artifact_verify as verify


class ArtifactVerificationTests(unittest.TestCase):
    def _archive(self, root: Path, *, bad_page_hash: bool = False) -> Path:
        archive_path = root / "artifact.zip"
        page_records = []
        with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_STORED) as archive:
            for page in verify.EXPECTED_PAGES:
                image = verify.PNG_SIGNATURE + f"page-{page}".encode()
                archive.writestr(f"pages/page-{page:03d}.png", image)
                page_records.append({
                    "physical_page": page,
                    "image_path": f"pages/page-{page:03d}.png",
                    "image_sha256": "0" * 64 if bad_page_hash and page == verify.EXPECTED_PAGES[0] else hashlib.sha256(image).hexdigest(),
                    "image_size_bytes": len(image),
                    "render_dpi": 120,
                })
            manifest = {
                "schema_version": 1,
                "kind": "sandero_brochure_render_only_receipt",
                "package_id": verify.PACKAGE_ID,
                "source": {"path": verify.SOURCE_PATH, "sha256": verify.SOURCE_SHA256, "page_count": 21},
                "operation": {
                    "type": "render_only", "text_extraction_performed": False, "ocr_performed": False,
                    "rendered_pages": list(verify.EXPECTED_PAGES),
                },
                "pages": page_records,
            }
            archive.writestr("render-manifest.json", json.dumps(manifest).encode())
        return archive_path

    def _patched_constants(self, archive: Path):
        with zipfile.ZipFile(archive) as item:
            manifest = item.read("render-manifest.json")
        return patch.multiple(
            verify,
            ARTIFACT_SHA256=hashlib.sha256(archive.read_bytes()).hexdigest(),
            MANIFEST_SHA256=hashlib.sha256(manifest).hexdigest(),
        )

    def test_accepts_exact_contract_archive_and_returns_page_receipt(self):
        with tempfile.TemporaryDirectory() as temporary:
            archive = self._archive(Path(temporary))
            with self._patched_constants(archive):
                receipt = verify.verify_artifact(archive)
            self.assertEqual(receipt["status"], "verified")
            self.assertEqual(receipt["verified_page_count"], 14)
            self.assertEqual(receipt["rendered_pages"], list(verify.EXPECTED_PAGES))

    def test_rejects_archive_digest_mismatch_before_reading_contents(self):
        with tempfile.TemporaryDirectory() as temporary:
            archive = self._archive(Path(temporary))
            with self.assertRaisesRegex(verify.ArtifactVerificationError, "ZIP SHA-256 mismatch"):
                verify.verify_artifact(archive)

    def test_rejects_page_hash_mismatch(self):
        with tempfile.TemporaryDirectory() as temporary:
            archive = self._archive(Path(temporary), bad_page_hash=True)
            with self._patched_constants(archive):
                with self.assertRaisesRegex(verify.ArtifactVerificationError, "image integrity mismatch"):
                    verify.verify_artifact(archive)

    def test_rejects_wrong_manifest_source_identity(self):
        with tempfile.TemporaryDirectory() as temporary:
            archive = self._archive(Path(temporary))
            with zipfile.ZipFile(archive, "a") as item:
                manifest = json.loads(item.read("render-manifest.json"))
                manifest["source"]["sha256"] = "f" * 64
                item.writestr("render-manifest.json", json.dumps(manifest).encode())
            with self._patched_constants(archive):
                with self.assertRaisesRegex(verify.ArtifactVerificationError, "source identity mismatch"):
                    verify.verify_artifact(archive)

    def test_rejects_unexpected_archive_entries(self):
        with tempfile.TemporaryDirectory() as temporary:
            archive = self._archive(Path(temporary))
            with zipfile.ZipFile(archive, "a") as item:
                item.writestr("../escape.txt", b"no")
            with self._patched_constants(archive):
                with self.assertRaisesRegex(verify.ArtifactVerificationError, "unsafe ZIP entry path"):
                    verify.verify_artifact(archive)


if __name__ == "__main__":
    unittest.main()
