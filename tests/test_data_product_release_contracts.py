from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path

REPOSITORY = Path(__file__).resolve().parents[1]


class DataProductReleaseContractTests(unittest.TestCase):
    def test_unified_cli_routes_release_command(self) -> None:
        completed = subprocess.run(
            [
                sys.executable,
                str(REPOSITORY / "tools" / "dkb.py"),
                "data-product-release",
                "--help",
            ],
            cwd=REPOSITORY,
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        self.assertEqual(completed.returncode, 0, completed.stderr)
        self.assertIn("--output-directory", completed.stdout)
        self.assertIn("--commit-sha", completed.stdout)
        self.assertIn("--verify", completed.stdout)

    def test_candidate_workflow_is_non_publishing_and_reproducibly_verified(self) -> None:
        text = (
            REPOSITORY / ".github" / "workflows" / "data-product-release.yml"
        ).read_text(encoding="utf-8")
        self.assertIn("  pull_request:\\n", text)
        self.assertIn("  workflow_dispatch:\\n", text)
        self.assertNotIn("\\n  push:\\n", text)
        self.assertNotIn("\\n  schedule:\\n", text)
        self.assertIn("permissions:\\n  contents: read\\n", text)
        self.assertIn(
            "if: github.event_name == 'pull_request' || github.ref == 'refs/heads/main'",
            text,
        )
        self.assertNotIn("publish-release:", text)
        self.assertNotIn("gh release create", text)
        self.assertIn("RELEASE_DIR_A: release-candidate-a", text)
        self.assertIn("RELEASE_DIR_B: release-candidate-b", text)
        self.assertIn("Build first independent release candidate", text)
        self.assertIn("Build second independent release candidate", text)
        self.assertIn("Verify first release candidate", text)
        self.assertIn("Verify second release candidate", text)
        self.assertIn('diff -qr "${RELEASE_DIR_A}" "${RELEASE_DIR_B}"', text)
        self.assertIn("Materialize both offline workspaces", text)
        self.assertIn("write_workspace_index", text)
        self.assertIn("data-product-workspace-verify --workspace-directory candidate-workspace-a", text)
        self.assertIn("data-product-workspace-verify --workspace-directory candidate-workspace-b", text)
        self.assertIn("path: release-candidate-a", text)
        self.assertIn("retention-days: 30", text)

    def test_publisher_requires_exact_approved_candidate_identity(self) -> None:
        path = (
            REPOSITORY / ".github" / "workflows" / "publish-approved-data-product.yml"
        )
        text = path.read_text(encoding="utf-8")
        self.assertIn("  workflow_dispatch:", text)
        self.assertNotIn("  pull_request:", text)
        self.assertIn("      contents: write", text)
        self.assertIn("      actions: read", text)
        self.assertIn("github.ref == 'refs/heads/main'", text)
        self.assertIn("current_main", text)
        self.assertIn("head_sha == $sha", text)
        self.assertIn("workflow_dispatch", text)
        self.assertIn('conclusion == "success"', text)
        self.assertIn("artifact_id", text)
        self.assertIn("expired == false", text)
        self.assertIn("artifact-ids:", text)
        self.assertIn("--commit-sha", text)
        self.assertIn("--verify", text)
        self.assertIn("gh release create", text)
        self.assertIn('--target "${SOURCE_SHA}"', text)
        self.assertIn("SHA256SUMS", text)



if __name__ == "__main__":
    unittest.main()
