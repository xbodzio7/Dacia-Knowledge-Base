from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch, Mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import dkb_ae_import_executor as executor


class TrustedImporterExecutionTests(unittest.TestCase):
    def _fixture(self, root: Path) -> tuple[Path, Path, dict]:
        (root / "data/master").mkdir(parents=True)
        (root / "data/master/configuration_attribute_values.csv").write_text(
            "id\n1\n", encoding="utf-8"
        )
        (root / "tools").mkdir()
        (root / "tools/import_configuration_values.py").write_text(
            "# trusted stub\n", encoding="utf-8"
        )
        spec = root / "project/packages/demo/spec.json"
        spec.parent.mkdir(parents=True)
        spec.write_text("{}", encoding="utf-8")
        manifest = root / "project/packages/demo/import-manifest.json"
        manifest.write_text('{"package_id":"demo"}', encoding="utf-8")
        digest = executor.sha256(manifest)
        (root / ".dkb-ae-staging.json").write_text(json.dumps({
            "schema_version": 1,
            "purpose": "dkb_ae_approved_import_staging",
            "package_id": "demo",
            "manifest_sha256": digest,
            "created_by_workflow": "dkb-ae-approved-import",
        }), encoding="utf-8")
        validated = {
            "package_id": "demo",
            "manifest_path": "project/packages/demo/import-manifest.json",
            "operations": [{
                "id": "op_1",
                "importer_type": "configuration_values",
                "spec_path": "project/packages/demo/spec.json",
            }],
        }
        return manifest, root / "data/master/configuration_attribute_values.csv", validated

    def test_plan_adapter_calls_only_fixed_non_apply_command(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            manifest, _, validated = self._fixture(root)
            completed = Mock(returncode=0, stdout="Missing: 2\nPASS\n", stderr="")
            with patch.object(executor, "validate_manifest", return_value=validated), patch.object(
                executor.subprocess, "run", return_value=completed
            ) as run:
                result = executor.execute_plan(root, manifest)
            args = run.call_args.args[0]
            self.assertNotIn("--apply", args)
            self.assertNotIn("--verify", args)
            self.assertIn("--skip-source-text", args)
            self.assertEqual(result["status"], "trusted_import_plan_passed")
            self.assertFalse(result["writes_performed"])
            self.assertTrue(result["master_data"]["unchanged"])

    def test_range_adapter_uses_fixed_range_importer_and_master_table(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            manifest, _, validated = self._fixture(root)
            range_master = root / "data/master/configuration_attribute_value_ranges.csv"
            range_master.write_text("id\\n1\\n", encoding="utf-8")
            validated["operations"][0]["importer_type"] = "configuration_value_ranges"
            completed = Mock(returncode=0, stdout="Missing: 1\\nPASS\\n", stderr="")
            with patch.object(executor, "validate_manifest", return_value=validated), patch.object(
                executor.subprocess, "run", return_value=completed
            ) as run:
                result = executor.execute_plan(root, manifest)
            command = run.call_args.args[0]
            self.assertIn("import_configuration_value_ranges.py", command[1])
            self.assertNotIn("--apply", command)
            self.assertNotIn("--verify", command)
            self.assertIn("--skip-source-text", command)
            self.assertTrue(result["master_data"]["unchanged"])
            self.assertIn("data/master/configuration_attribute_value_ranges.csv", result["master_data"]["tables"])

            writeback = (ROOT / ".github/workflows/dkb-ae-approved-import-writeback.yml").read_text(encoding="utf-8")
            self.assertIn("tests.test_configuration_value_ranges", writeback)


    def test_price_adapter_uses_fixed_price_importer_and_master_table(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            manifest, _, validated = self._fixture(root)
            price_master = root / "data/master/configuration_prices.csv"
            price_master.write_text("id\\n1\\n", encoding="utf-8")
            validated["operations"][0]["importer_type"] = "configuration_prices"
            completed = Mock(returncode=0, stdout="Missing: 1\\nPASS\\n", stderr="")
            with patch.object(executor, "validate_manifest", return_value=validated), patch.object(
                executor.subprocess, "run", return_value=completed
            ) as run:
                result = executor.execute_plan(root, manifest)
            command = run.call_args.args[0]
            self.assertIn("import_configuration_prices.py", command[1])
            self.assertNotIn("--apply", command)
            self.assertNotIn("--verify", command)
            self.assertTrue(result["master_data"]["unchanged"])
            self.assertIn("data/master/configuration_prices.csv", result["master_data"]["tables"])

    def test_availability_adapter_uses_fixed_importer_and_master_table(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            manifest, _, validated = self._fixture(root)
            availability_master = root / "data/master/configuration_attribute_availability.csv"
            availability_master.write_text("id\\n1\\n", encoding="utf-8")
            validated["operations"][0]["importer_type"] = "configuration_attribute_availability"
            completed = Mock(returncode=0, stdout="Missing: 1\\nPASS\\n", stderr="")
            with patch.object(executor, "validate_manifest", return_value=validated), patch.object(
                executor.subprocess, "run", return_value=completed
            ) as run:
                result = executor.execute_plan(root, manifest)
            command = run.call_args.args[0]
            self.assertIn("import_configuration_attribute_availability.py", command[1])
            self.assertNotIn("--apply", command)
            self.assertNotIn("--verify", command)
            self.assertTrue(result["master_data"]["unchanged"])
            self.assertIn("data/master/configuration_attribute_availability.csv", result["master_data"]["tables"])

    def test_failed_importer_plan_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            manifest, _, validated = self._fixture(root)
            completed = Mock(returncode=1, stdout="", stderr="source check failed")
            with patch.object(executor, "validate_manifest", return_value=validated), patch.object(
                executor.subprocess, "run", return_value=completed
            ):
                with self.assertRaisesRegex(executor.ExecutionError, "source check failed"):
                    executor.execute_plan(root, manifest)

    def test_approved_apply_requires_exact_manifest_digest_and_confirmation(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            manifest, _, validated = self._fixture(root)
            digest = executor.sha256(manifest)
            with patch.dict("os.environ", {
                "GITHUB_ACTIONS": "true",
                "GITHUB_REF": "refs/heads/main",
                "DKB_AE_APPROVED_STAGING_ROOT": str(root.resolve()),
            }), patch.object(executor, "validate_manifest", return_value=validated):
                with self.assertRaisesRegex(executor.ExecutionError, "SHA-256"):
                    executor.execute_approved_apply(
                        root, manifest, approval=f"APPLY:demo:{digest}",
                        expected_manifest_sha256="0" * 64,
                    )
                with self.assertRaisesRegex(executor.ExecutionError, "explicit approval"):
                    executor.execute_approved_apply(
                        root, manifest, approval="APPLY:demo",
                        expected_manifest_sha256=digest,
                    )
                with patch.dict("os.environ", {
                    "GITHUB_ACTIONS": "false",
                    "GITHUB_REF": "refs/heads/main",
                    "DKB_AE_APPROVED_STAGING_ROOT": str(root.resolve()),
                }):
                    with self.assertRaisesRegex(executor.ExecutionError, "GitHub Actions staging"):
                        executor.execute_approved_apply(
                            root, manifest, approval=f"APPLY:demo:{digest}",
                            expected_manifest_sha256=digest,
                        )

    def test_approved_apply_runs_fixed_apply_then_verify_and_records_hashes(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            manifest, master, validated = self._fixture(root)
            digest = executor.sha256(manifest)
            completed_apply = Mock(returncode=0, stdout="Missing: 1\nPASS\n", stderr="")
            completed_verify = Mock(returncode=0, stdout="Missing: 0\nPASS\n", stderr="")
            with patch.dict("os.environ", {
                "GITHUB_ACTIONS": "true",
                "GITHUB_REF": "refs/heads/main",
                "DKB_AE_APPROVED_STAGING_ROOT": str(root.resolve()),
            }), patch.object(executor, "validate_manifest", return_value=validated), patch.object(
                executor.subprocess, "run", side_effect=[completed_apply, completed_verify]
            ) as run:
                result = executor.execute_approved_apply(
                    root, manifest, approval=f"APPLY:demo:{digest}",
                    expected_manifest_sha256=digest,
                )
            commands = [call.args[0] for call in run.call_args_list]
            self.assertIn("--apply", commands[0])
            self.assertIn("--verify", commands[1])
            self.assertIn("--skip-source-text", commands[0])
            self.assertIn("--skip-source-text", commands[1])
            self.assertIn("--skip-source-text", result["apply_operations"][0]["command"])
            self.assertIn("--skip-source-text", result["verify_operations"][0]["command"])
            self.assertEqual(result["status"], "trusted_import_apply_and_verify_passed")
            self.assertEqual(result["mode"], "approved_staged_apply")
            self.assertFalse(result["publication_performed"])
            self.assertEqual(result["manifest_sha256"], digest)
            self.assertEqual(result["operation_count"], 1)
            self.assertTrue(result["master_data"]["sha256_before"])
            self.assertTrue(result["master_data"]["sha256_after"])

    def test_approved_availability_apply_tracks_availability_master_table(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            manifest, _, validated = self._fixture(root)
            availability_master = root / "data/master/configuration_attribute_availability.csv"
            availability_master.write_text("id\\n1\\n", encoding="utf-8")
            validated["operations"][0]["importer_type"] = "configuration_attribute_availability"
            digest = executor.sha256(manifest)
            completed_apply = Mock(returncode=0, stdout="Missing: 1\\nPASS\\n", stderr="")
            completed_verify = Mock(returncode=0, stdout="Missing: 0\\nPASS\\n", stderr="")
            with patch.dict("os.environ", {
                "GITHUB_ACTIONS": "true",
                "GITHUB_REF": "refs/heads/main",
                "DKB_AE_APPROVED_STAGING_ROOT": str(root.resolve()),
            }), patch.object(executor, "validate_manifest", return_value=validated), patch.object(
                executor.subprocess, "run", side_effect=[completed_apply, completed_verify]
            ) as run:
                result = executor.execute_approved_apply(
                    root, manifest, approval=f"APPLY:demo:{digest}",
                    expected_manifest_sha256=digest,
                )
            self.assertIn("data/master/configuration_attribute_availability.csv", result["master_data"]["tables"])
            self.assertIn("import_configuration_attribute_availability.py", run.call_args_list[0].args[0][1])
            self.assertIn("--apply", run.call_args_list[0].args[0])
            self.assertIn("--verify", run.call_args_list[1].args[0])

    def test_approved_apply_rejects_importer_failure_before_verify(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            manifest, _, validated = self._fixture(root)
            digest = executor.sha256(manifest)
            failed = Mock(returncode=1, stdout="", stderr="apply rejected")
            with patch.dict("os.environ", {
                "GITHUB_ACTIONS": "true",
                "GITHUB_REF": "refs/heads/main",
                "DKB_AE_APPROVED_STAGING_ROOT": str(root.resolve()),
            }), patch.object(executor, "validate_manifest", return_value=validated), patch.object(
                executor.subprocess, "run", return_value=failed
            ) as run:
                with self.assertRaisesRegex(executor.ExecutionError, "apply rejected"):
                    executor.execute_approved_apply(
                        root, manifest, approval=f"APPLY:demo:{digest}",
                        expected_manifest_sha256=digest,
                    )
            self.assertEqual(run.call_count, 1)


if __name__ == "__main__":
    unittest.main()
