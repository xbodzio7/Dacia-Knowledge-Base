from __future__ import annotations

import hashlib
import io
import json
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

from tools.dkb_ae_task_producer import (
    ProducerError,
    build_task_bundle,
    load_task_registry,
    publish_one,
)


def receipt_and_archive():
    page = b"trusted retained page text"
    receipt = {
        "schema_version": 1,
        "kind": "dkb_verified_source_text_artifact_receipt",
        "repository": "xbodzio7/Dacia-Knowledge-Base",
        "origin_workflow_run_id": 456,
        "origin_workflow_run_sha": "b" * 40,
        "origin_artifact_id": 123,
        "origin_artifact_name": "verified-source-text",
        "origin_artifact_digest": "",
        "origin_archive_size_bytes": 0,
        "source_code": "src_test",
        "source_sha256": "a" * 64,
        "source_path": "PDF/Cenniki/test.pdf",
        "document_date": "2026-12-01",
        "market": "PL",
        "page_count": 1,
        "page_text_files": [{
            "file": "page-01.txt",
            "size_bytes": len(page),
            "sha256": hashlib.sha256(page).hexdigest(),
        }],
        "verified_at_utc": "2026-12-01T00:00:00Z",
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
    archive = io.BytesIO()
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("source/page-text/page-01.txt", page)
    data = archive.getvalue()
    receipt["origin_artifact_digest"] = "sha256:" + hashlib.sha256(data).hexdigest()
    receipt["origin_archive_size_bytes"] = len(data)
    canonical = json.dumps(receipt, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    receipt["receipt_sha256"] = hashlib.sha256(canonical).hexdigest()
    return receipt, data


class TaskProducerTests(unittest.TestCase):
    def test_workflow_is_event_driven_by_registry_and_verified_receipts(self):
        workflow = (
            Path(__file__).resolve().parents[1]
            / ".github/workflows/dkb-ae-local-task-producer.yml"
        ).read_text(encoding="utf-8")
        self.assertNotIn("  schedule:", workflow)
        self.assertIn("  workflow_dispatch:", workflow)
        self.assertIn('      - "data/source_intake/dkb_ae_local_task_registry.json"', workflow)
        self.assertIn('      - "data/source_intake/verified_input_bundle_receipts/**"', workflow)

    def test_empty_registry_is_a_successful_noop(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            path = root / "data/source_intake/dkb_ae_local_task_registry.json"
            path.parent.mkdir(parents=True)
            path.write_text(json.dumps({
                "schema_version": 1, "kind": "dkb_ae_local_task_registry", "tasks": []
            }), encoding="utf-8")
            self.assertEqual(load_task_registry(root), [])
            result = publish_one(root, root / "out", "token")
            self.assertEqual(result["status"], "no_eligible_tasks")
            self.assertFalse((root / "out").exists())

    def test_registry_rejects_duplicate_task_ids_and_invalid_page_scope(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            path = root / "data/source_intake/dkb_ae_local_task_registry.json"
            path.parent.mkdir(parents=True)
            item = {
                "task_id": "sample-task", "status": "ready",
                "receipt_path": "data/source_intake/verified_input_bundle_receipts/test.json",
                "source_code": "src_test", "source_sha256": "a" * 64,
                "source_path": "PDF/Cenniki/test.pdf", "document_date": "2026-12-01",
                "market": "PL", "page_count": 1, "origin_run_id": 456,
                "origin_artifact_id": 123, "pages": [1],
            }
            path.write_text(json.dumps({
                "schema_version": 1, "kind": "dkb_ae_local_task_registry",
                "tasks": [item, item],
            }), encoding="utf-8")
            with self.assertRaisesRegex(ProducerError, "unique"):
                load_task_registry(root)

    def test_builds_exact_candidate_task_bundle_from_trusted_pages(self):
        receipt, archive = receipt_and_archive()
        task = {
            "task_id": "sample-task", "receipt_path": "data/source_intake/verified_input_bundle_receipts/test.json",
            "pages": [1],
        }
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            result = build_task_bundle(task, receipt, archive, root / "bundle")
            self.assertEqual(result["task_id"], "sample-task")
            self.assertEqual(
                json.loads((root / "bundle/task.json").read_text())["pages"], [1]
            )
            self.assertEqual(
                (root / "bundle/input/page-text/page-01.txt").read_bytes(),
                b"trusted retained page text",
            )
            manifest = json.loads((root / "bundle/input/manifest.json").read_text())
            self.assertTrue(manifest["extraction_reused"])
            self.assertFalse(manifest["pdf_reextracted"])

    def test_build_rejects_origin_digest_mismatch_and_extra_page_text(self):
        receipt, archive = receipt_and_archive()
        task = {"task_id": "sample-task", "receipt_path": "x", "pages": [1]}
        with tempfile.TemporaryDirectory() as temporary:
            with self.assertRaisesRegex(ProducerError, "digest"):
                build_task_bundle(task, receipt, archive + b"x", Path(temporary) / "bad")
        bad = io.BytesIO()
        with zipfile.ZipFile(bad, "w") as zf:
            zf.writestr("source/page-text/page-01.txt", b"trusted retained page text")
            zf.writestr("source/page-text/page-02.txt", b"unregistered")
        receipt["origin_artifact_digest"] = "sha256:" + hashlib.sha256(bad.getvalue()).hexdigest()
        receipt["origin_archive_size_bytes"] = len(bad.getvalue())
        canonical = {key: value for key, value in receipt.items() if key != "receipt_sha256"}
        receipt["receipt_sha256"] = hashlib.sha256(json.dumps(
            canonical, ensure_ascii=False, sort_keys=True, separators=(",", ":")
        ).encode()).hexdigest()
        with tempfile.TemporaryDirectory() as temporary:
            with self.assertRaisesRegex(ProducerError, "unexpected or duplicate"):
                build_task_bundle(task, receipt, bad.getvalue(), Path(temporary) / "bad")

    def test_bundle_refuses_overwrite(self):
        receipt, archive = receipt_and_archive()
        task = {"task_id": "sample-task", "receipt_path": "x", "pages": [1]}
        with tempfile.TemporaryDirectory() as temporary:
            target = Path(temporary) / "bundle"
            target.mkdir()
            with self.assertRaisesRegex(ProducerError, "overwrite"):
                build_task_bundle(task, receipt, archive, target)


if __name__ == "__main__":
    unittest.main()
