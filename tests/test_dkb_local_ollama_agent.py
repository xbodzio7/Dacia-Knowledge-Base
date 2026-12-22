from __future__ import annotations

import hashlib
import json
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from tools.dkb_local_ollama_agent import (
    AgentError,
    _inside,
    process_task,
    requeue_failed_task,
    validate_task,
)


class LocalOllamaAgentTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)
        (self.root / "input" / "page-text").mkdir(parents=True)
        (self.root / "input" / "manifest.json").write_text("{}", encoding="utf-8")
        (self.root / "tools").mkdir()
        self.runner = self.root / "tools" / "dkb_ollama_batch_runner.py"
        self.runner.write_text("# trusted runner placeholder\n", encoding="utf-8")
        self.task_dir = self.root / "agent-inbox"
        self.task_dir.mkdir()
        self.task_path = self.task_dir / "striker.json"
        self.task = {
            "schema_version": 1,
            "kind": "dkb_local_ollama_task",
            "task_id": "striker-my26",
            "manifest": "input/manifest.json",
            "page_text_dir": "input/page-text",
            "output_dir": "candidates",
            "pages": [1, 2, 3],
            "model": "qwen2.5:7b-instruct",
            "timeout_seconds": 1200,
        }
        self.task_path.write_text(json.dumps(self.task), encoding="utf-8")
        for page in self.task["pages"]:
            (self.root / "input" / "page-text" / f"page-{page:02d}.txt").write_text(f"Page {page} evidence", encoding="utf-8")

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def test_valid_task_resolves_only_inside_work_root(self) -> None:
        result = validate_task(self.task, self.root)
        self.assertEqual(result["task_id"], "striker-my26")
        self.assertEqual(result["pages"], [1, 2, 3])
        self.assertEqual(result["output_dir"], self.root / "candidates")

    def test_rejects_parent_windows_and_unknown_paths_or_fields(self) -> None:
        for value in ("../outside", "C:\\outside", "\\\\server\\share"):
            with self.subTest(value=value):
                with self.assertRaises(AgentError):
                    _inside(self.root, value, "path")
        invalid = dict(self.task, shell_command="python arbitrary.py")
        with self.assertRaisesRegex(AgentError, "unsupported fields"):
            validate_task(invalid, self.root)

    def test_completed_task_is_persisted_and_not_repeated(self) -> None:
        def successful_run(command, **kwargs):
            output_dir = self.root / "candidates"
            output_dir.mkdir(exist_ok=True)
            for page in self.task["pages"]:
                text = f"Page {page} evidence"
                result = {
                    "kind": "dkb_ollama_semantic_candidates",
                    "source": {"source_code": "src_test", "source_sha256": "a" * 64, "page": page},
                    "input_text_sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
                    "candidates": [{"value": text}],
                    "safety": {"candidate_only": True, "master_data_mutated": False},
                }
                (output_dir / f"page-{page:02d}.candidates.json").write_text(json.dumps(result), encoding="utf-8")
            return SimpleNamespace(returncode=0, stdout="done", stderr="")
        manifest = {"source_code": "src_test", "source_sha256": "a" * 64}
        (self.root / "input" / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
        with patch("tools.dkb_local_ollama_agent.subprocess.run", side_effect=successful_run) as run:
            first = process_task(self.task_path, work_root=self.root, runner_path=self.runner)
            second = process_task(self.task_path, work_root=self.root, runner_path=self.runner)
        self.assertEqual(first["status"], "completed")
        self.assertEqual(first["candidate_count"], 3)
        self.assertEqual(second["status"], "already_completed")
        run.assert_called_once()
        state = json.loads((self.root / "agent-state" / "striker-my26.json").read_text(encoding="utf-8"))
        self.assertEqual(state["status"], "completed")
        self.assertFalse(state["master_data_mutated"])

    def test_failed_permanent_task_can_be_explicitly_requeued_without_losing_outputs(self) -> None:
        state_dir = self.root / "agent-state"
        state_dir.mkdir()
        state_path = state_dir / "striker-my26.json"
        state_path.write_text(json.dumps({
            "schema_version": 1,
            "task_id": "striker-my26",
            "status": "failed_permanent",
            "attempts": 3,
            "last_error": "retry_limit_reached",
            "last_exit_code": 2,
            "last_stderr": "duplicate candidate",
            "finished_at": "2026-12-22T21:11:41Z",
        }), encoding="utf-8")
        output_dir = self.root / "candidates"
        output_dir.mkdir()
        retained = output_dir / "page-01.candidates.json"
        retained.write_text('{"retained":true}', encoding="utf-8")

        result = requeue_failed_task(self.root, "striker-my26")

        self.assertEqual(result["status"], "pending")
        self.assertTrue(result["candidate_outputs_preserved"])
        state = json.loads(state_path.read_text(encoding="utf-8"))
        self.assertEqual(state["attempts"], 0)
        self.assertIsNone(state["retry_after"])
        self.assertEqual(state["recovery_history"][0]["attempts"], 3)
        self.assertEqual(state["recovery_history"][0]["last_stderr"], "duplicate candidate")
        self.assertTrue(json.loads(retained.read_text(encoding="utf-8"))["retained"])

    def test_requeue_refuses_non_failed_tasks_and_unsafe_ids(self) -> None:
        state_dir = self.root / "agent-state"
        state_dir.mkdir()
        state_path = state_dir / "striker-my26.json"
        state_path.write_text(json.dumps({
            "schema_version": 1, "task_id": "striker-my26", "status": "running", "attempts": 1
        }), encoding="utf-8")
        with self.assertRaisesRegex(AgentError, "only failed_permanent"):
            requeue_failed_task(self.root, "striker-my26")
        with self.assertRaisesRegex(AgentError, "safe identifier"):
            requeue_failed_task(self.root, "../outside")

    def test_failed_attempt_uses_bounded_backoff_then_stops(self) -> None:
        failure = SimpleNamespace(returncode=2, stdout="", stderr="temporary Ollama error")
        start = datetime(2026, 12, 22, 12, 0, tzinfo=timezone.utc)
        with patch("tools.dkb_local_ollama_agent.subprocess.run", return_value=failure):
            first = process_task(self.task_path, work_root=self.root, runner_path=self.runner, now=start)
            self.assertEqual(first["status"], "retry_wait")
            retry_at = datetime.fromisoformat(first["retry_after"].replace("Z", "+00:00"))
            second = process_task(
                self.task_path, work_root=self.root, runner_path=self.runner,
                now=retry_at + timedelta(seconds=1),
            )
            self.assertEqual(second["status"], "retry_wait")
            retry_at = datetime.fromisoformat(second["retry_after"].replace("Z", "+00:00"))
            third = process_task(
                self.task_path, work_root=self.root, runner_path=self.runner,
                now=retry_at + timedelta(seconds=1),
            )
        self.assertEqual(third["status"], "failed_permanent")
        self.assertEqual(third["attempts"], 3)


if __name__ == "__main__":
    unittest.main()
