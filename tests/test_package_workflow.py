from __future__ import annotations

import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock


REPOSITORY = Path(__file__).resolve().parents[1]
TOOLS_DIRECTORY = REPOSITORY / "tools"
sys.path.insert(0, str(TOOLS_DIRECTORY))
import package_workflow  # noqa: E402
import existing_configuration_missing_data_analysis as missing_data_analysis  # noqa: E402


class PackageWorkflowTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory(
            prefix="dkb-workflow-test-",
            dir=REPOSITORY.parent,
        )
        root = Path(self.temporary_directory.name)
        self.root = root
        self.remote = root / "remote.git"
        self.repository = root / "repository"

        isolated_config = root / "gitconfig"
        isolated_config.write_text("", encoding="utf-8", newline="\n")
        self.git_environment = os.environ.copy()
        self.git_environment.pop("GIT_DIR", None)
        self.git_environment.pop("GIT_WORK_TREE", None)
        self.git_environment["GIT_CONFIG_NOSYSTEM"] = "1"
        self.git_environment["GIT_CONFIG_GLOBAL"] = str(isolated_config)

        self.run_external("git", "init", str(self.repository), cwd=root)
        self.run_git("config", "user.name", "DKB Tests")
        self.run_git("config", "user.email", "tests@example.com")
        self.run_git("config", "core.autocrlf", "false")

        (self.repository / "README.md").write_text(
            "baseline\n",
            encoding="utf-8",
            newline="\n",
        )
        self.run_git("add", "README.md")
        self.run_git("commit", "-m", "baseline")
        self.run_git("branch", "-M", "main")

        self.run_external(
            "git",
            "clone",
            "--bare",
            str(self.repository),
            str(self.remote),
            cwd=root,
        )
        self.run_git("remote", "add", "origin", str(self.remote))
        self.run_git("fetch", "origin")
        self.run_git(
            "branch",
            "--set-upstream-to",
            "origin/main",
            "main",
        )
        self.base_sha = self.run_git("rev-parse", "main")

    def tearDown(self) -> None:
        self.temporary_directory.cleanup()

    def run_external(
        self,
        *arguments: str,
        cwd: Path | None = None,
    ) -> str:
        completed = subprocess.run(
            arguments,
            cwd=cwd,
            env=self.git_environment,
            check=False,
            capture_output=True,
            text=True,
        )
        if completed.returncode != 0:
            self.fail(
                f"command failed ({completed.returncode}): "
                f"{' '.join(arguments)}\n"
                f"stdout:\n{completed.stdout}\n"
                f"stderr:\n{completed.stderr}"
            )
        return completed.stdout.strip()

    def run_git(self, *arguments: str) -> str:
        completed = subprocess.run(
            ["git", *arguments],
            cwd=self.repository,
            env=self.git_environment,
            check=False,
            capture_output=True,
            text=True,
        )
        if completed.returncode != 0:
            self.fail(
                f"git command failed ({completed.returncode}): "
                f"git {' '.join(arguments)}\n"
                f"stdout:\n{completed.stdout}\n"
                f"stderr:\n{completed.stderr}"
            )
        return completed.stdout.strip()

    def run_main(self, arguments: list[str]) -> tuple[int, str, str]:
        stdout = io.StringIO()
        stderr = io.StringIO()

        with (
            mock.patch.object(
                package_workflow,
                "repository_root",
                return_value=self.repository,
            ),
            redirect_stdout(stdout),
            redirect_stderr(stderr),
        ):
            result = package_workflow.main(arguments)

        return result, stdout.getvalue(), stderr.getvalue()

    def start_branch(self, branch: str = "tooling/test") -> None:
        result, _, stderr = self.run_main(["start", branch])
        self.assertEqual(result, 0, stderr)

    def commit_file(
        self,
        path: str = "tools/example.py",
        content: str = "print('ok')\n",
    ) -> None:
        target = self.repository / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8", newline="\n")
        self.run_git("add", path)
        self.run_git("commit", "-m", "package change")

    def write_manifest(
        self,
        *,
        branch: str = "tooling/test",
        base_sha: str | None = None,
        commit_message: str = "package change",
        paths: list[str] | None = None,
    ) -> Path:
        manifest = self.root / "package.json"
        manifest.write_text(
            json.dumps(
                {
                    "version": 1,
                    "branch": branch,
                    "base_sha": base_sha or self.base_sha,
                    "commit_message": commit_message,
                    "expected_commits": 1,
                    "paths": paths or ["tools/example.py"],
                },
                ensure_ascii=False,
                indent=2,
            )
            + "\n",
            encoding="utf-8",
            newline="\n",
        )
        return manifest

    def _assert_baseline_repair_workflow_contract(self) -> None:
        workflow = (
            REPOSITORY / ".github" / "workflows" / "baseline-repair.yml"
        ).read_text(encoding="utf-8")
        guidance = (
            REPOSITORY / "project" / "BASELINE_REPAIR_WORKFLOW.md"
        ).read_text(encoding="utf-8")
        self.assertIn("actions/create-github-app-token@64ab729a6294000f5aa4a4bc0b73d1f32bc45510 # v3.3.0", workflow)
        self.assertIn("repositories: Dacia-Knowledge-Base", workflow)
        self.assertIn("permission-contents: write", workflow)
        self.assertIn("token: ${{ steps.dkb-app-token.outputs.token || github.token }}", workflow)
        self.assertIn("APP_TOKEN_USED", workflow)
        self.assertIn("explicit dispatch skipped to avoid duplicate required checks", workflow)

        generator = workflow.split(
            "- name: Reject unexpected generated paths", 1
        )[1].split(
            "- name: Upload canonical generated files", 1
        )[0]
        self.assertIn('if [[ -z "$changed" ]]; then', generator)
        no_op_branch = generator.split(
            'if [[ -z "$changed" ]]; then', 1
        )[1].split("\n          fi\n", 1)[0]
        self.assertIn("continuing through the no-op verification", no_op_branch)
        self.assertNotIn("exit 1", no_op_branch)

        self.assertIn(
            'echo "target_head_sha=$EXPECTED_HEAD_SHA" >> "$GITHUB_OUTPUT"',
            workflow,
        )
        self.assertIn(
            'echo "target_head_sha=$(git rev-parse HEAD)" >> "$GITHUB_OUTPUT"',
            workflow,
        )
        dispatch = workflow.split(
            "- name: Verify exact PR head and dispatch required checks", 1
        )[1]
        self.assertIn("if: steps.apply.outcome == 'success'", dispatch)
        self.assertNotIn("if: steps.apply.outputs.changed == 'true'", dispatch)
        self.assertIn('workflow_id: "quality.yml", ref: branch', dispatch)
        self.assertIn(
            'workflow_id: "repository-baselines.yml", ref: branch',
            dispatch,
        )
        self.assertIn("attempt <= 10", dispatch)
        self.assertIn("setTimeout(resolve, 2000)", dispatch)
        self.assertIn("if (!verified)", dispatch)
        self.assertIn("refusing dispatch", dispatch)
        self.assertIn("pr.head.sha === targetHead", dispatch)
        self.assertIn("mainRef.object.sha === expectedBase", dispatch)

        self.assertIn("No-op repairs and dispatch guarantees", guidance)
        self.assertIn("unchanged head SHA", guidance)
        self.assertIn("bounded GitHub API reads", guidance)
        stepway = (
            REPOSITORY / ".github" / "workflows" / "stepway-brochure-import-runner.yml"
        ).read_text(encoding="utf-8")
        self.assertIn("workflow_dispatch:", stepway)
        self.assertIn(
            "workflow_dispatch with ref=main evaluates this workflow definition from main",
            stepway,
        )
        self.assertIn('if: github.ref == \'refs/heads/main\'', stepway)
        self.assertIn('cp -a "$GITHUB_WORKSPACE/." "$staging/"', stepway)
        self.assertIn("persist-credentials: false", stepway)
        self.assertIn("refs/heads/main", stepway)
        self.assertIn('git diff --name-only "$EXPECTED_HEAD_SHA"...HEAD', stepway)
        self.assertIn("data/master/configuration_attribute_values.csv", stepway)
        self.assertIn("data/master/configuration_attribute_availability.csv", stepway)
        self.assertIn("project/state.json", stepway)
        self.assertIn("tests.test_configuration_value_import_specs", stepway)
        self.assertIn("existing_configuration_missing_data_analysis.py --reports-only", stepway)
        self.assertIn("find . -type f ! -name MANIFEST.sha256 -print0", stepway)
        self.assertIn("sha256sum > MANIFEST.sha256", stepway)
        self.assertIn('tar --create --file "$RUNNER_TEMP/stepway-import.tar"', stepway)
        self.assertIn("path: ${{ steps.prepare.outputs.artifact_path }}", stepway)
        self.assertIn('cp -p -- "$path" "$destination"', stepway)
        self.assertNotIn("pr.base.sha !== mainRef.object.sha", stepway)
        self.assertIn('pr.base.ref !== "main"', stepway)
        self.assertIn('ref: "heads/main"', stepway)
        self.assertIn("git merge-base --is-ancestor refs/remotes/origin/main HEAD", stepway)
        self.assertIn("plan-summary:", stepway)
        self.assertIn("review-only", stepway)
        self.assertNotIn("write-back-import:", stepway)
        self.assertNotIn("confirm_apply", stepway)
        self.assertNotIn('operation: ', stepway)
        self.assertNotIn('operation === "apply"', stepway)
        self.assertNotIn("contents: write", stepway)
        self.assertNotIn("actions: write", stepway)
        self.assertNotIn("git push", stepway)
        self.assertNotIn("createWorkflowDispatch", stepway)
        self.assertNotIn('workflow_id, ref: branch', stepway)
        self.assertNotIn('cp -p -- "stepway-import/$path" "$path"', stepway)
        self.assertNotIn("pull_request_target:", stepway)
        self.assertNotIn("workflow_run:", stepway)

        quality = (
            REPOSITORY / ".github" / "workflows" / "quality.yml"
        ).read_text(encoding="utf-8")
        baselines = (
            REPOSITORY / ".github" / "workflows" / "repository-baselines.yml"
        ).read_text(encoding="utf-8")
        for candidate in (quality, baselines):
            self.assertRegex(candidate, r"(?m)^  pull_request:$")
            self.assertNotRegex(candidate, r"(?m)^  pull_request_target:\s*$")
            self.assertNotIn("workflow_run:", candidate)
            self.assertIn("github.event.pull_request.head.sha || github.sha", candidate)
            self.assertIn("persist-credentials: false", candidate)
        self.assertIn("Reject pull requests behind the current base branch", quality)
        self.assertIn("git merge-base --is-ancestor", quality)
        self.assertIn("github.event.pull_request.number || github.ref", quality)
        self.assertIn("Validate canonical package-state transition", quality)
        self.assertEqual(
            quality.count("python tools/existing_configuration_missing_data_analysis.py --reports-only"),
            1,
        )
        self.assertEqual(
            quality.count("python tools/configuration_gap_resolution_plan.py"),
            1,
        )
        diagnostics = quality.split(
            "- name: Prepare source-gap diagnostic reports", 1
        )[1].split(
            "- name: Upload source-gap diagnostic reports", 1
        )[0]
        self.assertIn("missing-data-analysis-json-copy.exit-code", diagnostics)
        self.assertIn("configuration-gap-resolution-plan-json-copy.exit-code", diagnostics)
        self.assertIn(
            '${RUNNER_TEMP}/configuration-gap-resolution-plan/configuration-gap-resolution-plan.json',
            diagnostics,
        )
        self.assertNotIn("existing_configuration_missing_data_analysis.py", diagnostics)
        self.assertNotIn("python tools/configuration_gap_resolution_plan.py", diagnostics)
        self.assertIn("Repository governance / main workflow integrity", baselines)
        self.assertIn("github.event_name == 'push'", baselines)
        self.assertIn("github.event_name == 'workflow_dispatch'", baselines)
        self.assertIn("allow_update_branch", baselines)
        self.assertIn("settings[key] === undefined", baselines)
        self.assertIn("is unverifiable through this response", baselines)
        self.assertIn("review_policy?.required_status_checks", baselines)
        self.assertNotIn("pull-requests: write", baselines)

    def test_run_git_ignores_ambient_git_context(self) -> None:
        hostile_environment = {
            "GIT_DIR": str(self.repository / ".git"),
            "GIT_WORK_TREE": str(REPOSITORY),
            "GIT_INDEX_FILE": str(REPOSITORY / ".git" / "index"),
        }

        with mock.patch.dict(
            os.environ,
            hostile_environment,
            clear=False,
        ):
            status = package_workflow.git_output(
                self.repository,
                "status",
                "--porcelain",
            )

        self.assertEqual(status, "")
        self._assert_baseline_repair_workflow_contract()

    def test_start_creates_branch_from_synchronized_main(self) -> None:
        result, stdout, stderr = self.run_main(
            ["start", "tooling/workflow-test"]
        )

        self.assertEqual(result, 0, stderr)
        self.assertEqual(
            self.run_git("branch", "--show-current"),
            "tooling/workflow-test",
        )
        self.assertIn("PACKAGE STARTED", stdout)

    def test_start_rejects_dirty_working_tree(self) -> None:
        (self.repository / "README.md").write_text(
            "dirty\n",
            encoding="utf-8",
            newline="\n",
        )

        result, _, stderr = self.run_main(
            ["start", "tooling/dirty"]
        )

        self.assertEqual(result, 1)
        self.assertIn("working tree is not clean", stderr)
        self.assertEqual(self.run_git("branch", "--show-current"), "main")

    def test_start_rejects_existing_local_branch(self) -> None:
        self.run_git("branch", "tooling/existing")

        result, _, stderr = self.run_main(
            ["start", "tooling/existing"]
        )

        self.assertEqual(result, 1)
        self.assertIn("local branch already exists", stderr)

    def test_review_accepts_untracked_file_inside_scope(self) -> None:
        self.start_branch()
        target = self.repository / "tools" / "new_tool.py"
        target.parent.mkdir()
        target.write_text(
            "print('ok')\n",
            encoding="utf-8",
            newline="\n",
        )

        result, stdout, stderr = self.run_main(
            ["review", "--allow", "tools"]
        )

        self.assertEqual(result, 0, stderr)
        self.assertIn("tools/new_tool.py", stdout)
        self.assertIn("PACKAGE REVIEW", stdout)

    def test_review_show_diff_includes_untracked_content(self) -> None:
        self.start_branch()
        target = self.repository / "tools" / "new_tool.py"
        target.parent.mkdir()
        target.write_text(
            "print('ok')\n",
            encoding="utf-8",
            newline="\n",
        )

        result, stdout, stderr = self.run_main(
            ["review", "--allow", "tools", "--show-diff"]
        )

        self.assertEqual(result, 0, stderr)
        self.assertIn("UNTRACKED FILES", stdout)
        self.assertIn("+++ b/tools/new_tool.py", stdout)
        self.assertIn("+print('ok')", stdout)

    def test_review_rejects_file_outside_scope(self) -> None:
        self.start_branch()
        (self.repository / "README.md").write_text(
            "changed\n",
            encoding="utf-8",
            newline="\n",
        )

        result, stdout, stderr = self.run_main(
            ["review", "--allow", "tools"]
        )

        self.assertEqual(result, 1)
        self.assertIn("OUTSIDE ALLOWED SCOPE", stdout)
        self.assertIn("outside the allowed scope", stderr)

    def test_review_runs_quality_when_requested(self) -> None:
        self.start_branch()
        target = self.repository / "tools" / "new_tool.py"
        target.parent.mkdir()
        target.write_text(
            "print('ok')\n",
            encoding="utf-8",
            newline="\n",
        )

        with mock.patch.object(
            package_workflow,
            "run_quality",
            return_value=0,
        ) as run_quality:
            result, _, stderr = self.run_main(
                ["review", "--allow", "tools", "--quality"]
            )

        self.assertEqual(result, 0, stderr)
        run_quality.assert_called_once_with(self.repository)

    def test_review_manifest_accepts_exact_scope_and_utf8_diff(
        self,
    ) -> None:
        self.start_branch()
        target = self.repository / "tools" / "zażółć.py"
        target.parent.mkdir()
        target.write_text(
            'print("gęślą jaźń")\n',
            encoding="utf-8",
            newline="\n",
        )
        manifest = self.write_manifest(
            paths=["tools/zażółć.py"],
        )

        result, stdout, stderr = self.run_main(
            [
                "review",
                "--manifest",
                str(manifest),
                "--show-diff",
            ]
        )

        self.assertEqual(result, 0, stderr)
        self.assertIn("PACKAGE MANIFEST", stdout)
        self.assertIn("tools/zażółć.py", stdout)
        self.assertIn('+print("gęślą jaźń")', stdout)

    def test_review_manifest_rejects_wrong_branch(self) -> None:
        self.start_branch()
        target = self.repository / "tools" / "example.py"
        target.parent.mkdir()
        target.write_text("print('ok')\n", encoding="utf-8")
        manifest = self.write_manifest(branch="tooling/other")

        result, _, stderr = self.run_main(
            ["review", "--manifest", str(manifest)]
        )

        self.assertEqual(result, 1)
        self.assertIn("manifest branch", stderr)

    def test_review_manifest_rejects_wrong_base_sha(self) -> None:
        self.start_branch()
        target = self.repository / "tools" / "example.py"
        target.parent.mkdir()
        target.write_text("print('ok')\n", encoding="utf-8")
        manifest = self.write_manifest(base_sha="0" * 40)

        result, _, stderr = self.run_main(
            ["review", "--manifest", str(manifest)]
        )

        self.assertEqual(result, 1)
        self.assertIn("origin/main moved", stderr)

    def test_review_manifest_rejects_path_mismatch(self) -> None:
        self.start_branch()
        (self.repository / "README.md").write_text(
            "changed\n",
            encoding="utf-8",
        )
        manifest = self.write_manifest(
            paths=["tools/example.py"],
        )

        result, _, stderr = self.run_main(
            ["review", "--manifest", str(manifest)]
        )

        self.assertEqual(result, 1)
        self.assertIn("working tree path manifest differs", stderr)

    def test_finish_manifest_accepts_exact_commit(self) -> None:
        self.start_branch()
        self.commit_file()
        manifest = self.write_manifest()

        result, stdout, stderr = self.run_main(
            ["finish", "--manifest", str(manifest)]
        )

        self.assertEqual(result, 0, stderr)
        self.assertIn("Manifest: PASS", stdout)
        self.assertIn("Subject: package change", stdout)

    def test_finish_manifest_rejects_multiple_commits(self) -> None:
        self.start_branch()
        self.commit_file()
        self.commit_file(
            path="tools/second.py",
            content="print('second')\n",
        )
        manifest = self.write_manifest(
            paths=["tools/example.py", "tools/second.py"],
        )

        result, _, stderr = self.run_main(
            ["finish", "--manifest", str(manifest)]
        )

        self.assertEqual(result, 1)
        self.assertIn("expected exactly 1 commit", stderr)

    def test_finish_manifest_rejects_wrong_subject(self) -> None:
        self.start_branch()
        self.commit_file()
        manifest = self.write_manifest(
            commit_message="different subject",
        )

        result, _, stderr = self.run_main(
            ["finish", "--manifest", str(manifest)]
        )

        self.assertEqual(result, 1)
        self.assertIn("commit subject differs", stderr)

    def test_finish_manifest_rejects_wrong_paths(self) -> None:
        self.start_branch()
        self.commit_file()
        manifest = self.write_manifest(
            paths=["README.md"],
        )

        result, _, stderr = self.run_main(
            ["finish", "--manifest", str(manifest)]
        )

        self.assertEqual(result, 1)
        self.assertIn("committed path manifest differs", stderr)

    def test_finish_reports_clean_committed_package(self) -> None:
        self.start_branch()
        self.commit_file()

        result, stdout, stderr = self.run_main(["finish"])

        self.assertEqual(result, 0, stderr)
        self.assertIn("Commits: 1", stdout)
        self.assertIn("tools/example.py", stdout)
        self.assertIn("git push -u origin tooling/test", stdout)

    def test_finish_rejects_dirty_working_tree(self) -> None:
        self.start_branch()
        self.commit_file()
        (self.repository / "README.md").write_text(
            "dirty\n",
            encoding="utf-8",
            newline="\n",
        )

        result, _, stderr = self.run_main(["finish"])

        self.assertEqual(result, 1)
        self.assertIn("working tree is not clean", stderr)

    def test_finish_rejects_branch_without_commits(self) -> None:
        self.start_branch()

        result, _, stderr = self.run_main(["finish"])

        self.assertEqual(result, 1)
        self.assertIn("no commits ahead", stderr)

    def test_path_is_allowed_handles_files_and_directories(self) -> None:
        self.assertTrue(
            package_workflow.path_is_allowed(
                "tools/dkb.py",
                ["tools"],
            )
        )
        self.assertTrue(
            package_workflow.path_is_allowed(
                "README.md",
                ["README.md"],
            )
        )
        self.assertFalse(
            package_workflow.path_is_allowed(
                "tests/test_dkb.py",
                ["tools"],
            )
        )


    def test_review_manifest_quality_writes_default_receipt(self) -> None:
        self.start_branch()
        target = self.repository / "tools" / "example.py"
        target.parent.mkdir()
        target.write_text("print('ok')\\n", encoding="utf-8")
        manifest = self.write_manifest()

        with mock.patch(
            "package_receipt.run_quality_and_write_receipt",
            return_value=0,
        ) as run_quality:
            result, _, stderr = self.run_main(
                [
                    "review",
                    "--manifest",
                    str(manifest),
                    "--quality",
                ]
            )

        self.assertEqual(result, 0, stderr)
        run_quality.assert_called_once_with(
            self.repository,
            mock.ANY,
            base_ref="origin/main",
            receipt_path=self.root / "quality-receipt.json",
            log_path=self.root / "quality.log",
        )

    def test_review_rejects_receipt_without_quality(self) -> None:
        manifest = self.write_manifest()

        result, _, stderr = self.run_main(
            [
                "review",
                "--manifest",
                str(manifest),
                "--receipt",
                str(self.root / "receipt.json"),
            ]
        )

        self.assertEqual(result, 1)
        self.assertIn("require --manifest --quality", stderr)


if __name__ == "__main__":
    unittest.main()
