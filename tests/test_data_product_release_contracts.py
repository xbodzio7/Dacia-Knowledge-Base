from __future__ import annotations

import subprocess
import sys
import tempfile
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
        workflow = path.read_text(encoding="utf-8")
        self.assertIn("  workflow_dispatch:", workflow)
        self.assertNotIn("  pull_request:", workflow)
        self.assertIn("      version:", workflow)
        self.assertNotIn("      source_sha:", workflow)
        self.assertNotIn("      candidate_run_id:", workflow)
        self.assertNotIn("      artifact_id:", workflow)
        self.assertIn("contents: write", workflow)
        self.assertIn("actions: read", workflow)
        self.assertIn("github.ref == 'refs/heads/main'", workflow)
        self.assertIn("Discover and verify the exact matching candidate", workflow)
        self.assertIn("Reconfirm main has not moved before publication", workflow)
        self.assertIn("gh release create", workflow)
        self.assertIn('--target "${SOURCE_SHA}"', workflow)
        self.assertIn("SHA256SUMS", workflow)
        self.assertNotIn("actions/download-artifact", workflow)

        helper = (
            REPOSITORY / "tools" / "publish_approved_data_product_candidate.py"
        ).read_text(encoding="utf-8")
        self.assertIn('run.get("head_sha") == source_sha', helper)
        self.assertIn('run.get("event") == "workflow_dispatch"', helper)
        self.assertIn('run.get("conclusion") == "success"', helper)
        self.assertIn('run.get("head_branch") == "main"', helper)
        self.assertIn("actions/artifacts/{artifact_id}/zip", helper)
        self.assertIn("verify_artifact_digest(temporary_zip, digest)", helper)
        self.assertIn('manifest.get("release_version") != version', helper)
        self.assertIn('manifest.get("repository_commit") != source_sha', helper)
        self.assertIn("data_product_release.py", helper)
        self.assertIn("No unexpired, digest-verified candidate artifact", helper)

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


    def test_resolver_skips_newer_wrong_version_and_selects_exact_older_candidate(self) -> None:
        import hashlib
        import json
        import zipfile
        from tools.publish_approved_data_product_candidate import resolve_candidate

        source_sha = "a" * 40
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            archives = {}
            artifact_metadata = {}
            for run_id, artifact_id, version in (
                (10, 110, "1.20.0"),
                (9, 109, "1.21.0"),
            ):
                archive_path = root / f"{artifact_id}.zip"
                with zipfile.ZipFile(archive_path, "w") as archive:
                    archive.writestr(
                        "data-product-release-manifest.json",
                        json.dumps(
                            {
                                "release_version": version,
                                "repository_commit": source_sha,
                            }
                        ),
                    )
                digest = hashlib.sha256(archive_path.read_bytes()).hexdigest()
                archives[artifact_id] = archive_path
                artifact_metadata[run_id] = {
                    "artifacts": [
                        {
                            "id": artifact_id,
                            "name": "versioned-data-product-release-candidate",
                            "expired": False,
                            "digest": f"sha256:{digest}",
                        }
                    ]
                }

            runs = {
                "workflow_runs": [
                    {
                        "id": 10,
                        "path": ".github/workflows/data-product-release.yml",
                        "event": "workflow_dispatch",
                        "status": "completed",
                        "conclusion": "success",
                        "head_branch": "main",
                        "head_sha": source_sha,
                        "created_at": "2026-12-07T10:02:00Z",
                    },
                    {
                        "id": 9,
                        "path": ".github/workflows/data-product-release.yml",
                        "event": "workflow_dispatch",
                        "status": "completed",
                        "conclusion": "success",
                        "head_branch": "main",
                        "head_sha": source_sha,
                        "created_at": "2026-12-07T10:01:00Z",
                    },
                ]
            }

            def fake_api(*arguments):
                endpoint = arguments[-1]
                if endpoint.endswith("/git/ref/heads/main"):
                    return {"object": {"sha": source_sha}}
                if "actions/workflows/data-product-release.yml/runs?" in endpoint:
                    return runs
                if "/runs/10/artifacts?" in endpoint:
                    return artifact_metadata[10]
                if "/runs/9/artifacts?" in endpoint:
                    return artifact_metadata[9]
                raise AssertionError(f"Unexpected GitHub API endpoint: {endpoint}")

            def fake_download(artifact_id, destination):
                destination.write_bytes(archives[artifact_id].read_bytes())

            verified = []

            def fake_verify(version, commit_sha, output_directory):
                verified.append(
                    (version, commit_sha, sorted(p.name for p in output_directory.iterdir()))
                )

            selected = resolve_candidate(
                "xbodzio7/Dacia-Knowledge-Base",
                "1.21.0",
                source_sha,
                root / "selected",
                api_json=fake_api,
                download_artifact=fake_download,
                verify_candidate=fake_verify,
            )
            self.assertEqual(selected[0:2], (9, 109))
            self.assertEqual(selected[2], artifact_metadata[9]["artifacts"][0]["digest"])
            self.assertEqual(verified[0][0:2], ("1.21.0", source_sha))


    def test_resolver_refuses_different_digests_for_same_version_and_sha(self) -> None:
        import hashlib
        import json
        import zipfile
        from tools.publish_approved_data_product_candidate import resolve_candidate

        source_sha = "c" * 40
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            archives = {}
            artifact_sets = {}
            for run_id, artifact_id, extra_file in (
                (12, 212, "first.txt"),
                (11, 211, "second.txt"),
            ):
                archive_path = root / f"{artifact_id}.zip"
                with zipfile.ZipFile(archive_path, "w") as archive:
                    archive.writestr(
                        "data-product-release-manifest.json",
                        json.dumps(
                            {
                                "release_version": "1.21.0",
                                "repository_commit": source_sha,
                            }
                        ),
                    )
                    archive.writestr(extra_file, "different candidate bytes")
                digest = hashlib.sha256(archive_path.read_bytes()).hexdigest()
                archives[artifact_id] = archive_path
                artifact_sets[run_id] = {
                    "artifacts": [
                        {
                            "id": artifact_id,
                            "name": "versioned-data-product-release-candidate",
                            "expired": False,
                            "digest": f"sha256:{digest}",
                        }
                    ]
                }

            runs = {
                "workflow_runs": [
                    {
                        "id": run_id,
                        "path": ".github/workflows/data-product-release.yml",
                        "event": "workflow_dispatch",
                        "status": "completed",
                        "conclusion": "success",
                        "head_branch": "main",
                        "head_sha": source_sha,
                        "created_at": f"2026-12-07T10:0{index}:00Z",
                    }
                    for index, run_id in enumerate((12, 11), start=2)
                ]
            }

            def fake_api(*arguments):
                endpoint = arguments[-1]
                if endpoint.endswith("/git/ref/heads/main"):
                    return {"object": {"sha": source_sha}}
                if "actions/workflows/data-product-release.yml/runs?" in endpoint:
                    return runs
                for run_id, artifacts in artifact_sets.items():
                    if f"/runs/{run_id}/artifacts?" in endpoint:
                        return artifacts
                raise AssertionError(f"Unexpected GitHub API endpoint: {endpoint}")

            def fake_download(artifact_id, destination):
                destination.write_bytes(archives[artifact_id].read_bytes())

            with self.assertRaisesRegex(RuntimeError, "different artifact digests"):
                resolve_candidate(
                    "xbodzio7/Dacia-Knowledge-Base",
                    "1.21.0",
                    source_sha,
                    root / "selected",
                    api_json=fake_api,
                    download_artifact=fake_download,
                    verify_candidate=lambda *_: None,
                )



if __name__ == "__main__":
    unittest.main()
