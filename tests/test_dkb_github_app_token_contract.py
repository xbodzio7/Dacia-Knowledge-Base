"""Regression contract for repository-scoped GitHub App write credentials."""
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
HELPER = ROOT / ".github" / "actions" / "dkb-automation-token" / "action.yml"


class DkbGitHubAppTokenContractTests(unittest.TestCase):
    def test_helper_mints_a_short_lived_repo_scoped_app_token_with_minimal_project_permissions(self):
        action = HELPER.read_text(encoding="utf-8")
        self.assertIn("actions/create-github-app-token@fee1f7d63c2ff003460e3d139729b119787bc349", action)
        self.assertIn("repositories: ${{ inputs.repositories }}", action)
        self.assertIn("default: Dacia-Knowledge-Base", action)
        self.assertIn("permission-contents: write", action)
        self.assertIn("permission-pull-requests: write", action)
        self.assertIn("permission-actions: write", action)
        self.assertNotIn("permission-administration:", action)
        self.assertNotIn("permission-workflows:", action)

    def test_helper_has_explicit_fallback_until_owner_configures_app_secrets(self):
        action = HELPER.read_text(encoding="utf-8")
        self.assertIn("inputs.app-id != '' && inputs.private-key != ''", action)
        self.assertIn("value: ${{ steps.app.outputs.token || github.token }}", action)
        self.assertNotIn("echo \\\"token=", action)
        self.assertIn("steps.select.outputs.mode", action)
        self.assertIn("mode=github-token-fallback", action)
        self.assertIn("PR-triggered workflows may require manual approval", action)

    def test_all_privileged_write_paths_use_the_shared_token_helper(self):
        cases = {
            ".github/workflows/baseline-repair.yml": ("steps.dkb-auth.outputs.token", "github-token: ${{ steps.dkb-auth.outputs.token }}"),
            ".github/workflows/dkb-ae-approved-import-writeback.yml": ("steps.dkb-auth.outputs.token", "GH_TOKEN: ${{ steps.dkb-auth.outputs.token }}"),
            ".github/workflows/dkb-ae-auto-writeback-dispatch.yml": ("steps.dkb-auth.outputs.token", "GH_TOKEN: ${{ steps.dkb-auth.outputs.token }}"),
            ".github/workflows/verified-stepway-artifact-writeback.yml": ("steps.dkb-auth.outputs.token", "github-token: ${{ steps.dkb-auth.outputs.token }}"),
        }
        for relative, expected in cases.items():
            with self.subTest(workflow=relative):
                workflow = (ROOT / relative).read_text(encoding="utf-8")
                self.assertIn("./.github/actions/dkb-automation-token", workflow)
                for marker in expected:
                    self.assertIn(marker, workflow)
                self.assertIn("secrets.DKB_AUTOMATION_APP_ID", workflow)
                self.assertIn("secrets.DKB_AUTOMATION_APP_PRIVATE_KEY", workflow)


if __name__ == "__main__":
    unittest.main()
