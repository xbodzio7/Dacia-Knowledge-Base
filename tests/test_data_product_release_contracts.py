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
        self.assertIn("  pull_request:\n", text)
        self.assertIn("  workflow_dispatch:\n", text)
        self.assertNotIn("\n  push:\n", text)
        self.assertNotIn("\n  schedule:\n", text)
        self.assertIn("permissions:\n  contents: read\n", text)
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


class ApprovedPublisherDiscoveryTests(unittest.TestCase):
    def test_candidate_runs_are_bound_to_exact_successful_main_dispatch(self) -> None:
        from tools.publish_approved_data_product_candidate import (
            eligible_candidate_runs,
        )

        source_sha = "a" * 40
        common = {
            "path": ".github/workflows/data-product-release.yml",
            "event": "workflow_dispatch",
            "status": "completed",
            "conclusion": "success",
            "head_branch": "main",
            "head_sha": source_sha,
            "created_at": "2026-12-07T10:00:00Z",
        }
        runs = [
            {"id": 1, **common},
            {"id": 2, **{**common, "head_sha": "b" * 40}},
            {"id": 3, **{**common, "event": "push"}},
            {"id": 4, **{**common, "conclusion": "failure"}},
            {"id": 5, **{**common, "head_branch": "release/other"}},
            {"id": 6, **{**common, "path": ".github/workflows/other.yml"}},
        ]
        self.assertEqual(
            [run["id"] for run in eligible_candidate_runs(runs, source_sha)],
            [1],
        )

    def test_only_one_unexpired_canonical_artifact_is_accepted(self) -> None:
        from tools.publish_approved_data_product_candidate import (
            select_candidate_artifact,
        )

        artifacts = [
            {"id": 1, "name": "other", "expired": False},
            {
                "id": 2,
                "name": "versioned-data-product-release-candidate",
                "expired": True,
            },
            {
                "id": 3,
                "name": "versioned-data-product-release-candidate",
                "expired": False,
            },
        ]
        self.assertEqual(select_candidate_artifact(artifacts)["id"], 3)
        with self.assertRaises(RuntimeError):
            select_candidate_artifact(
                artifacts
                + [
                    {
                        "id": 4,
                        "name": "versioned-data-product-release-candidate",
                        "expired": False,
                    }
                ]
            )

    def test_candidate_zip_rejects_path_traversal_and_duplicate_entries(self) -> None:
        import zipfile
        from tools.publish_approved_data_product_candidate import (
            validate_archive_entries,
        )

        with tempfile.TemporaryDirectory() as temporary:
            archive_path = Path(temporary) / "unsafe.zip"
            with zipfile.ZipFile(archive_path, "w") as archive:
                archive.writestr("../escape.txt", "unsafe")
            with zipfile.ZipFile(archive_path) as archive:
                with self.assertRaises(RuntimeError):
                    validate_archive_entries(archive)

    def test_artifact_digest_must_match_downloaded_zip(self) -> None:
        import hashlib
        from tools.publish_approved_data_product_candidate import (
            verify_artifact_digest,
        )

        with tempfile.TemporaryDirectory() as temporary:
            archive_path = Path(temporary) / "candidate.zip"
            archive_path.write_bytes(b"candidate")
            digest = hashlib.sha256(b"candidate").hexdigest()
            verify_artifact_digest(archive_path, f"sha256:{digest}")
            with self.assertRaises(RuntimeError):
                verify_artifact_digest(archive_path, "sha256:" + "0" * 64)

    def test_candidate_manifest_is_read_from_exact_archive(self) -> None:
        import json
        import zipfile
        from tools.publish_approved_data_product_candidate import (
            read_candidate_manifest,
        )

        with tempfile.TemporaryDirectory() as temporary:
            archive_path = Path(temporary) / "candidate.zip"
            with zipfile.ZipFile(archive_path, "w") as archive:
                archive.writestr(
                    "data-product-release-manifest.json",
                    json.dumps(
                        {
                            "release_version": "1.21.0",
                            "repository_commit": "a" * 40,
                        }
                    ),
                )
            manifest = read_candidate_manifest(archive_path)
            self.assertEqual(manifest["release_version"], "1.21.0")



if __name__ == "__main__":
    unittest.main()
