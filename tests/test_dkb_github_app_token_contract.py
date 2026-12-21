"""Regression contract for repository-scoped GitHub App write credentials."""
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
HELPER = ROOT / ".github" / "actions" / "dkb-automation-token" / "action.yml"


class DkbGitHubAppTokenContractTests(unittest.TestCase):
    def test_helper_mints_a_short_lived_repo_scoped_app_token(self):
        action = HELPER.read_text(encoding="utf-8")
        self.assertIn("actions/create-github-app-token@fee1f7d63c2ff003460e3d139729b119787bc349", action)
        self.assertIn("repositories: ${{ inputs.repositories }}", action)
        self.assertIn("default: Dacia-Knowledge-Base", action)
        self.assertIn("permission-contents: ${{ inputs.permission-contents }}", action)
        self.assertIn("permission-pull-requests: ${{ inputs.permission-pull-requests }}", action)
        self.assertIn("permission-actions: ${{ inputs.permission-actions }}", action)
        self.assertNotIn("permission-administration:", action)
        self.assertNotIn("permission-workflows:", action)

    def test_helper_has_explicit_fallback_until_owner_configures_app_secrets(self):
        action = HELPER.read_text(encoding="utf-8")
        self.assertIn("inputs.app-id != '' && inputs.private-key != ''", action)
        self.assertIn("value: ${{ steps.app.outputs.token }}", action)
        self.assertIn("steps.select.outputs.mode", action)
        self.assertIn("mode=github-token-fallback", action)
        self.assertIn("PR-triggered workflows may require manual approval", action)

    def test_all_privileged_write_paths_use_the_shared_token_helper_with_narrow_scopes(self):
        cases = {
            ".github/workflows/baseline-repair.yml": (
                "github-token: ${{ steps.dkb-auth.outputs.token || github.token }}",
                "permission-contents: write",
                "permission-pull-requests: read",
                "permission-actions: write",
            ),
            ".github/workflows/dkb-ae-approved-import-writeback.yml": (
                "GH_TOKEN: ${{ steps.dkb-auth.outputs.token || github.token }}",
                "permission-contents: write",
                "permission-pull-requests: write",
            ),
            ".github/workflows/dkb-ae-auto-writeback-dispatch.yml": (
                "GH_TOKEN: ${{ steps.dkb-auth.outputs.token || github.token }}",
                "permission-actions: write",
            ),
            ".github/workflows/verified-stepway-artifact-writeback.yml": (
                "github-token: ${{ steps.dkb-auth.outputs.token || github.token }}",
                "permission-contents: write",
                "permission-pull-requests: read",
                "permission-actions: write",
            ),
        }
        for relative, expected in cases.items():
            with self.subTest(workflow=relative):
                workflow = (ROOT / relative).read_text(encoding="utf-8")
                self.assertIn("./.github/actions/dkb-automation-token", workflow)
                self.assertLess(
                    workflow.index("Check out trusted main for the shared credential helper"),
                    workflow.index("./.github/actions/dkb-automation-token"),
                )
                for marker in expected:
                    self.assertIn(marker, workflow)
                self.assertIn("secrets.DKB_AUTOMATION_APP_ID", workflow)
                self.assertIn("secrets.DKB_AUTOMATION_APP_PRIVATE_KEY", workflow)
                if relative.endswith("verified-stepway-artifact-writeback.yml"):
                    checkout = workflow.split("- name: Check out the exact PR branch", 1)[1].split(
                        "- name: Download and verify exact artifact bytes", 1
                    )[0]
                    self.assertIn("persist-credentials: false", checkout)
                    self.assertIn("token: ${{ github.token }}", checkout)
                    self.assertIn('GH_TOKEN: ${{ github.token }}', workflow)
                    self.assertIn('GH_TOKEN: ${{ steps.dkb-auth.outputs.token || github.token }}', workflow)

        coverage = (ROOT / ".github/workflows/verified-pdf-candidate-coverage-refresh.yml").read_text(encoding="utf-8")
        self.assertIn("./.github/actions/dkb-automation-token", coverage)
        self.assertIn("permission-contents: write", coverage)
        self.assertIn("persist-credentials: false", coverage)
        self.assertIn("DKB_WRITE_TOKEN: ${{ steps.dkb-app-token.outputs.token || github.token }}", coverage)
        self.assertIn('git -c http.extraheader="AUTHORIZATION: basic ${AUTH_HEADER}" push', coverage)
        self.assertLess(coverage.index("Regenerate current evidence reconciliation"), coverage.index("DKB_WRITE_TOKEN:"))
        self.assertNotIn("token: ${{ steps.dkb-app-token.outputs.token", coverage.split("Regenerate current evidence reconciliation", 1)[0])

        ae = (ROOT / ".github/workflows/dkb-autonomous-engine.yml").read_text(encoding="utf-8")
        merge = ae.split("- name: Merge only exact-head PRs with all six required checks passed", 1)[0]
        self.assertIn("permission-pull-requests: write", merge)
        self.assertIn("./.github/actions/dkb-automation-token", merge)
        self.assertIn("github-token: ${{ steps.dkb-merge-token.outputs.token || github.token }}", ae)
        self.assertLess(ae.index("Create merge-only DKB GitHub App token"), ae.index("Merge only exact-head PRs with all six required checks passed"))


if __name__ == "__main__":
    unittest.main()
