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
        _assert_approved_publisher_discovery_contracts(self)


def _assert_approved_publisher_discovery_contracts(testcase: unittest.TestCase) -> None:
    import hashlib
    import json
    import zipfile
    from tools.publish_approved_data_product_candidate import (
        eligible_candidate_runs,
        read_candidate_manifest,
        resolve_candidate,
        select_candidate_artifact,
        validate_archive_entries,
        verify_artifact_digest,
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
    testcase.assertEqual(
        [run["id"] for run in eligible_candidate_runs(runs, source_sha)],
        [1],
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
    testcase.assertEqual(select_candidate_artifact(artifacts)["id"], 3)
    with testcase.assertRaises(RuntimeError):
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

    with tempfile.TemporaryDirectory() as temporary:
        root = Path(temporary)
        unsafe_archive = root / "unsafe.zip"
        with zipfile.ZipFile(unsafe_archive, "w") as archive:
            archive.writestr("../escape.txt", "unsafe")
        with zipfile.ZipFile(unsafe_archive) as archive:
            with testcase.assertRaises(RuntimeError):
                validate_archive_entries(archive)

        digest_archive = root / "digest.zip"
        digest_archive.write_bytes(b"candidate")
        digest = hashlib.sha256(b"candidate").hexdigest()
        verify_artifact_digest(digest_archive, f"sha256:{digest}")
        with testcase.assertRaises(RuntimeError):
            verify_artifact_digest(digest_archive, "sha256:" + "0" * 64)

        manifest_archive = root / "manifest.zip"
        with zipfile.ZipFile(manifest_archive, "w") as archive:
            archive.writestr(
                "data-product-release-manifest.json",
                json.dumps(
                    {
                        "release_version": "1.21.0",
                        "repository_commit": source_sha,
                    }
                ),
            )
        manifest = read_candidate_manifest(manifest_archive)
        testcase.assertEqual(manifest["release_version"], "1.21.0")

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

        candidate_runs = {
            "workflow_runs": [
                {
                    "id": 10,
                    **common,
                    "created_at": "2026-12-07T10:02:00Z",
                },
                {
                    "id": 9,
                    **common,
                    "created_at": "2026-12-07T10:01:00Z",
                },
            ]
        }

        def fake_api(*arguments):
            endpoint = arguments[-1]
            if endpoint.endswith("/git/ref/heads/main"):
                return {"object": {"sha": source_sha}}
            if "actions/workflows/data-product-release.yml/runs?" in endpoint:
                return candidate_runs
            if "/runs/10/artifacts?" in endpoint:
                return artifact_metadata[10]
            if "/runs/9/artifacts?" in endpoint:
                return artifact_metadata[9]
            raise AssertionError(f"Unexpected GitHub API endpoint: {endpoint}")

        def fake_download(artifact_id, destination):
            destination.write_bytes(archives[artifact_id].read_bytes())

        verified = []

        def fake_verify(version, commit_sha, output_directory):
            verified.append((version, commit_sha))

        selected = resolve_candidate(
            "xbodzio7/Dacia-Knowledge-Base",
            "1.21.0",
            source_sha,
            root / "selected",
            api_json=fake_api,
            download_artifact=fake_download,
            verify_candidate=fake_verify,
        )
        testcase.assertEqual(selected[0:2], (9, 109))
        testcase.assertEqual(
            selected[2], artifact_metadata[9]["artifacts"][0]["digest"]
        )
        testcase.assertEqual(verified, [("1.21.0", source_sha)])

    with tempfile.TemporaryDirectory() as temporary:
        root = Path(temporary)
        archives = {}
        artifact_sets = {}
        conflicting_runs = []
        for index, (run_id, artifact_id, extra_file) in enumerate(
            ((12, 212, "first.txt"), (11, 211, "second.txt")),
            start=2,
        ):
            archive_path = root / f"{artifact_id}.zip"
            with zipfile.ZipFile(archive_path, "w") as archive:
                archive.writestr(
                    "data-product-release-manifest.json",
                    json.dumps(
                        {
                            "release_version": "1.21.0",
                            "repository_commit": "c" * 40,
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
            conflicting_runs.append(
                {
                    "id": run_id,
                    **{
                        **common,
                        "head_sha": "c" * 40,
                        "created_at": f"2026-12-07T10:0{index}:00Z",
                    },
                }
            )

        def conflict_api(*arguments):
            endpoint = arguments[-1]
            if endpoint.endswith("/git/ref/heads/main"):
                return {"object": {"sha": "c" * 40}}
            if "actions/workflows/data-product-release.yml/runs?" in endpoint:
                return {"workflow_runs": conflicting_runs}
            for run_id, artifacts_for_run in artifact_sets.items():
                if f"/runs/{run_id}/artifacts?" in endpoint:
                    return artifacts_for_run
            raise AssertionError(f"Unexpected GitHub API endpoint: {endpoint}")

        def conflict_download(artifact_id, destination):
            destination.write_bytes(archives[artifact_id].read_bytes())

        with tempfile.TemporaryDirectory() as output_temporary:
            with testcase.assertRaisesRegex(RuntimeError, "different artifact digests"):
                resolve_candidate(
                    "xbodzio7/Dacia-Knowledge-Base",
                    "1.21.0",
                    "c" * 40,
                    Path(output_temporary) / "selected",
                    api_json=conflict_api,
                    download_artifact=conflict_download,
                    verify_candidate=lambda *_: None,
                )



if __name__ == "__main__":
    unittest.main()
