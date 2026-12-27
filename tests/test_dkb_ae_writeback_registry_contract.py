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

    def test_approved_import_accepts_only_exact_main_approval_receipt_push(self) -> None:
        workflow = (ROOT / ".github/workflows/dkb-ae-approved-import.yml").read_text(encoding="utf-8")
        self.assertIn('  push:', workflow)
        self.assertIn('      - "project/packages/**/import-approval.json"', workflow)
        self.assertIn('EVENT_NAME: ${{ github.event_name }}', workflow)
        self.assertIn('git diff-tree --no-commit-id --name-only -r "$GITHUB_SHA"', workflow)
        self.assertIn('receipt["approval"] != f"APPLY:{package_id}:{digest}"', workflow)
        self.assertIn('MANIFEST_PATH: ${{ steps.approval.outputs.manifest_path }}', workflow)
        self.assertIn('APPROVAL: ${{ steps.approval.outputs.approval }}', workflow)
        self.assertIn('github.ref == \'refs/heads/main\'', workflow)
        self.assertIn('ref: ${{ github.sha }}', workflow)
        self.assertIn('persist-credentials: false', workflow)

    def test_writeback_hash_validation_and_install_paths_come_from_registry(self) -> None:
        workflow = (ROOT / ".github/workflows/dkb-ae-approved-import-writeback.yml").read_text(encoding="utf-8")
        self.assertIn("from tools.dkb_ae_trusted_importers import IMPORTER_REGISTRY", workflow)
        self.assertIn('legacy_values_name = pathlib.PurePosixPath(IMPORTER_REGISTRY["configuration_values"][1]).name', workflow)
        self.assertIn("for _, target in IMPORTER_REGISTRY.values()", workflow)
        self.assertIn("for _, target in IMPORTER_REGISTRY.values():", workflow)
        self.assertNotIn('"configuration_attribute_values.csv"', workflow)
        self.assertNotIn("exact six-file artifact", workflow)
        self.assertIn("const artifactDigest = artifact.digest", workflow)
        self.assertIn("/^sha256:[0-9a-f]{64}$/.test(artifactDigest)", workflow)
        self.assertIn("core.setOutput(\"artifact_digest\", artifactDigest)", workflow)
        self.assertIn("EXPECTED_ARTIFACT_DIGEST: ${{ steps.verify.outputs.artifact_digest }}", workflow)
        self.assertIn("artifact_digest != f\"sha256:{digest.hexdigest()}\"", workflow)
        self.assertLess(
            workflow.index("artifact_digest != f\"sha256:{digest.hexdigest()}\""),
            workflow.index("with zipfile.ZipFile(archive)"),
        )


if __name__ == "__main__":
    unittest.main()
