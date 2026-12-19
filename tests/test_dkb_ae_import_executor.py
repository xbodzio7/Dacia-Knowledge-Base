from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch, Mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import dkb_ae_import_executor as executor


class TrustedImporterExecutionTests(unittest.TestCase):
    def test_plan_adapter_calls_only_fixed_non_apply_command(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "data/master").mkdir(parents=True)
            (root / "data/master/configuration_attribute_values.csv").write_text("id\n1\n", encoding="utf-8")
            (root / "tools").mkdir()
            (root / "tools/import_configuration_values.py").write_text("# trusted stub\n", encoding="utf-8")
            spec = root / "project/packages/demo/spec.json"
            spec.parent.mkdir(parents=True)
            spec.write_text("{}", encoding="utf-8")
            manifest = root / "project/packages/demo/import-manifest.json"
            manifest.write_text("{}", encoding="utf-8")
            validated = {
                "package_id": "demo",
                "manifest_path": "project/packages/demo/import-manifest.json",
                "operations": [{
                    "id": "op_1",
                    "importer_type": "configuration_values",
                    "spec_path": "project/packages/demo/spec.json",
                }],
            }
            completed = Mock(returncode=0, stdout="Missing: 2\nPASS\n", stderr="")
            with patch.object(executor, "validate_manifest", return_value=validated), patch.object(
                executor.subprocess, "run", return_value=completed
            ) as run:
                result = executor.execute_plan(root, manifest)
            args = run.call_args.args[0]
            self.assertNotIn("--apply", args)
            self.assertNotIn("--verify", args)
            self.assertEqual(result["status"], "trusted_import_plan_passed")
            self.assertFalse(result["writes_performed"])
            self.assertTrue(result["master_data"]["unchanged"])

    def test_failed_importer_plan_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "data/master").mkdir(parents=True)
            (root / "data/master/configuration_attribute_values.csv").write_text("id\n1\n", encoding="utf-8")
            (root / "tools").mkdir()
            (root / "tools/import_configuration_values.py").write_text("# trusted stub\n", encoding="utf-8")
            spec = root / "project/packages/demo/spec.json"
            spec.parent.mkdir(parents=True)
            spec.write_text("{}", encoding="utf-8")
            manifest = root / "project/packages/demo/import-manifest.json"
            manifest.write_text("{}", encoding="utf-8")
            validated = {
                "package_id": "demo",
                "manifest_path": "project/packages/demo/import-manifest.json",
                "operations": [{
                    "id": "op_1",
                    "importer_type": "configuration_values",
                    "spec_path": "project/packages/demo/spec.json",
                }],
            }
            completed = Mock(returncode=1, stdout="", stderr="source check failed")
            with patch.object(executor, "validate_manifest", return_value=validated), patch.object(
                executor.subprocess, "run", return_value=completed
            ):
                with self.assertRaisesRegex(executor.ExecutionError, "source check failed"):
                    executor.execute_plan(root, manifest)


if __name__ == "__main__":
    unittest.main()
