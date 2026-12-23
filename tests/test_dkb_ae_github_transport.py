from __future__ import annotations

import hashlib
import io
import json
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

from tools.dkb_ae_github_transport import (
    TransportError,
    _candidate_payloads,
    _safe_archive_members,
    _validate_bundle_file_set,
    fetch_task,
)


class GithubTransportTests(unittest.TestCase):
    def _archive(self) -> bytes:
        task = {
            "schema_version": 1,
            "kind": "dkb_local_ollama_task",
            "task_id": "unit-test-task",
            "manifest": "input/manifest.json",
            "page_text_dir": "input/page-text",
            "output_dir": "candidates",
            "pages": [1],
            "model": "qwen2.5:7b-instruct",
            "timeout_seconds": 1200,
        }
        manifest = {"source_code": "src_test", "source_sha256": "a" * 64}
        output = io.BytesIO()
        with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            archive.writestr("task.json", json.dumps(task))
            archive.writestr("input/manifest.json", json.dumps(manifest))
            archive.writestr("input/page-text/page-01.txt", "retained evidence")
        return output.getvalue()

    def test_archive_rejects_traversal_and_bundle_extra_files(self) -> None:
        bad = io.BytesIO()
        with zipfile.ZipFile(bad, "w") as archive:
            archive.writestr("../outside.txt", "bad")
        with zipfile.ZipFile(io.BytesIO(bad.getvalue())) as archive:
            with self.assertRaises(TransportError):
                _safe_archive_members(archive)
        with self.assertRaisesRegex(TransportError, "outside"):
            _validate_bundle_file_set({
                "task.json", "input/manifest.json",
                "input/page-text/page-01.txt", "unexpected.txt",
            })

    def test_archive_rejects_windows_paths_and_symlinks(self) -> None:
        for name in ("C:/outside.txt", "input\\..\\outside.txt"):
            data = io.BytesIO()
            with zipfile.ZipFile(data, "w") as archive:
                archive.writestr(name, "bad")
            with zipfile.ZipFile(io.BytesIO(data.getvalue())) as archive:
                with self.subTest(name=name), self.assertRaises(TransportError):
                    _safe_archive_members(archive)

        data = io.BytesIO()
        with zipfile.ZipFile(data, "w") as archive:
            info = zipfile.ZipInfo("input/link")
            info.create_system = 3
            info.external_attr = (0o120777 << 16)
            archive.writestr(info, "target")
        with zipfile.ZipFile(io.BytesIO(data.getvalue())) as archive:
            with self.assertRaises(TransportError):
                _safe_archive_members(archive)

    def test_fetch_verifies_digest_and_binds_task_to_worker_root(self) -> None:
        archive = self._archive()
        digest = "sha256:" + hashlib.sha256(archive).hexdigest()
        item = {
            "task_id": "unit-test-task",
            "artifact_id": 123,
            "artifact_name": "DKB_AE_Local_Task_unit-test-task",
            "artifact_digest": digest,
            "origin_run_id": 456,
            "origin_run_sha": "b" * 40,
            "origin_run_url": "https://github.com/example/run/456",
        }
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            with patch("tools.dkb_ae_github_transport.list_available_tasks", return_value=[item]), \
                 patch("tools.dkb_ae_github_transport._json_request", return_value={
                     "name": item["artifact_name"], "expired": False, "digest": digest
                 }), \
                 patch("tools.dkb_ae_github_transport._request", return_value=archive):
                result = fetch_task("test-token", "unit-test-task", root)
            self.assertTrue(Path(result["task_file"]).is_file())
            task = json.loads(Path(result["task_file"]).read_text(encoding="utf-8"))
            self.assertEqual(task["manifest"], "remote-tasks/unit-test-task/input/manifest.json")
            origin = json.loads((root / "remote-tasks/unit-test-task/transport-origin.json").read_text(encoding="utf-8"))
            self.assertEqual(origin["artifact_digest"], digest)
            self.assertEqual(origin["origin_run_sha"], "b" * 40)

    def test_fetch_refuses_digest_mismatch_before_extracting(self) -> None:
        archive = self._archive()
        item = {
            "task_id": "unit-test-task",
            "artifact_id": 123,
            "artifact_name": "DKB_AE_Local_Task_unit-test-task",
            "artifact_digest": "sha256:" + "0" * 64,
        }
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            with patch("tools.dkb_ae_github_transport.list_available_tasks", return_value=[item]), \
                 patch("tools.dkb_ae_github_transport._json_request", return_value={
                     "name": item["artifact_name"], "expired": False, "digest": item["artifact_digest"]
                 }), \
                 patch("tools.dkb_ae_github_transport._request", return_value=archive):
                with self.assertRaisesRegex(TransportError, "does not match"):
                    fetch_task("test-token", "unit-test-task", root)
            self.assertFalse((root / "remote-tasks").exists())

    def test_submission_payload_is_candidate_only_and_binds_origin_receipt(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            task_root = root / "remote-tasks" / "unit-test-task"
            candidate_dir = task_root / "candidates"
            candidate_dir.mkdir(parents=True)
            (task_root / "input").mkdir()
            (task_root / "input/manifest.json").write_text(json.dumps({
                "source_code": "src_test", "source_sha256": "a" * 64
            }), encoding="utf-8")
            (task_root / "transport-origin.json").write_text(json.dumps({
                "task_id": "unit-test-task",
                "origin_run_id": 456,
                "origin_run_sha": "b" * 40,
                "artifact_id": 123,
                "artifact_digest": "sha256:" + "c" * 64,
            }), encoding="utf-8")
            (root / "agent-inbox").mkdir()
            (root / "agent-inbox/unit-test-task.json").write_text("{}", encoding="utf-8")
            (root / "agent-state").mkdir()
            (root / "agent-state/unit-test-task.json").write_text(json.dumps({
                "task_id": "unit-test-task", "status": "completed", "candidate_count": 1
            }), encoding="utf-8")
            candidate = {
                "kind": "dkb_ollama_semantic_candidates",
                "source": {"source_code": "src_test", "source_sha256": "a" * 64},
                "candidates": [{"value": "evidence"}],
                "safety": {"candidate_only": True, "master_data_mutated": False},
            }
            (candidate_dir / "page-01.candidates.json").write_text(json.dumps(candidate), encoding="utf-8")
            files, receipt = _candidate_payloads(root, "unit-test-task")
            self.assertEqual(len(files), 2)
            self.assertEqual(receipt["origin_artifact_id"], 123)
            self.assertEqual(receipt["origin_run_id"], 456)
            self.assertFalse(receipt["master_data_mutated"])
            self.assertTrue(receipt["review_required"])
            self.assertEqual(receipt["receipt_sha256"], hashlib.sha256(json.dumps({
                key: value for key, value in receipt.items() if key != "receipt_sha256"
            }, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest())

    def test_submission_rejects_non_candidate_or_mutating_output(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            task_root = root / "remote-tasks" / "unit-test-task"
            (task_root / "candidates").mkdir(parents=True)
            (task_root / "input").mkdir()
            (task_root / "input/manifest.json").write_text(json.dumps({
                "source_code": "src_test", "source_sha256": "a" * 64
            }), encoding="utf-8")
            (task_root / "transport-origin.json").write_text(json.dumps({
                "task_id": "unit-test-task", "artifact_digest": "sha256:" + "c" * 64
            }), encoding="utf-8")
            (root / "agent-inbox").mkdir()
            (root / "agent-inbox/unit-test-task.json").write_text("{}", encoding="utf-8")
            (root / "agent-state").mkdir()
            (root / "agent-state/unit-test-task.json").write_text(json.dumps({
                "task_id": "unit-test-task", "status": "completed"
            }), encoding="utf-8")
            (task_root / "candidates/page-01.candidates.json").write_text(json.dumps({
                "kind": "dkb_ollama_semantic_candidates",
                "source": {"source_code": "src_test", "source_sha256": "a" * 64},
                "candidates": [],
                "safety": {"candidate_only": True, "master_data_mutated": True},
            }), encoding="utf-8")
            with self.assertRaisesRegex(TransportError, "review-only/source identity"):
                _candidate_payloads(root, "unit-test-task")


if __name__ == "__main__":
    unittest.main()
