"""Regression contract for registry-derived AE artifact and write-back paths."""
from __future__ import annotations

import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class ApprovedWritebackRegistryContractTests(unittest.TestCase):
    def test_apply_artifact_hashes_come_from_trusted_registry(self) -> None:
        workflow = (ROOT / ".github/workflows/dkb-ae-approved-import.yml").read_text(encoding="utf-8")
        self.assertIn("from tools.dkb_ae_trusted_importers import IMPORTER_REGISTRY", workflow)
        self.assertIn('IMPORTER_REGISTRY["configuration_values"][1]', workflow)
        self.assertIn("for _, target in IMPORTER_REGISTRY.values()", workflow)
        self.assertNotIn('"data/master/configuration_attribute_values.csv"', workflow)

    def test_writeback_hash_validation_and_install_paths_come_from_registry(self) -> None:
        workflow = (ROOT / ".github/workflows/dkb-ae-approved-import-writeback.yml").read_text(encoding="utf-8")
        self.assertIn("from tools.dkb_ae_trusted_importers import IMPORTER_REGISTRY", workflow)
        self.assertIn('legacy_values_name = pathlib.PurePosixPath(IMPORTER_REGISTRY["configuration_values"][1]).name', workflow)
        self.assertIn("for _, target in IMPORTER_REGISTRY.values()", workflow)
        self.assertIn("for _, target in IMPORTER_REGISTRY.values():", workflow)
        self.assertNotIn('"configuration_attribute_values.csv"', workflow)
        self.assertNotIn("exact six-file artifact", workflow)
        self.assertIn("actions/create-github-app-token@64ab729a6294000f5aa4a4bc0b73d1f32bc45510 # v3.3.0", workflow)
        self.assertIn("repositories: Dacia-Knowledge-Base", workflow)
        self.assertIn("permission-contents: write", workflow)
        self.assertIn("permission-pull-requests: write", workflow)
        self.assertIn("token: ${{ steps.dkb-app-token.outputs.token || github.token }}", workflow)
        self.assertIn("GH_TOKEN: ${{ steps.dkb-app-token.outputs.token || github.token }}", workflow)

        # All other privileged write-back workflows use the same pinned,
        # repository-scoped App token, but request only Contents: write.
        for relative in (
            ".github/workflows/baseline-repair.yml",
            ".github/workflows/verified-stepway-artifact-writeback.yml",
            ".github/workflows/verified-pdf-candidate-coverage-refresh.yml",
        ):
            with self.subTest(workflow=relative):
                content = (ROOT / relative).read_text(encoding="utf-8")
                self.assertIn(
                    "actions/create-github-app-token@64ab729a6294000f5aa4a4bc0b73d1f32bc45510 # v3.3.0",
                    content,
                )
                self.assertIn("vars.DKB_AUTOMATION_APP_ID", content)
                self.assertIn("secrets.DKB_AUTOMATION_APP_PRIVATE_KEY", content)
                self.assertIn("permission-contents: write", content)
                self.assertIn(
                    "token: ${{ steps.dkb-app-token.outputs.token || github.token }}",
                    content,
                )
        self.assertFalse((ROOT / ".github/actions/dkb-automation-token/action.yml").exists())
        # The autonomous merge supervisor uses a separate, narrowly scoped
        # Pull requests: write token only for the final exact-head merge call.
        engine = (ROOT / ".github/workflows/dkb-autonomous-engine.yml").read_text(encoding="utf-8")
        self.assertIn(
            "actions/create-github-app-token@64ab729a6294000f5aa4a4bc0b73d1f32bc45510 # v3.3.0",
            engine,
        )
        self.assertIn("permission-pull-requests: write", engine)
        self.assertIn(
            "github-token: ${{ steps.dkb-merge-token.outputs.token || github.token }}",
            engine,
        )


if __name__ == "__main__":
    unittest.main()
