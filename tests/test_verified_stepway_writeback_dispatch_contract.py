from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
WRITEBACK = ROOT / ".github" / "workflows" / "verified-stepway-artifact-writeback.yml"


class VerifiedStepwayWritebackDispatchContractTests(unittest.TestCase):
    def test_writeback_dispatches_required_checks_after_commit(self) -> None:
        workflow = WRITEBACK.read_text(encoding="utf-8")
        self.assertIn("  actions: write", workflow)
        self.assertIn("await github.rest.actions.createWorkflowDispatch({", workflow)
        self.assertIn('["quality.yml", "repository-baselines.yml"]', workflow)
        self.assertLess(
            workflow.index('git push origin HEAD'),
            workflow.index("Dispatch required PR checks after write-back"),
        )

    def test_dispatched_workflows_support_workflow_dispatch(self) -> None:
        for name in ("quality.yml", "repository-baselines.yml"):
            with self.subTest(workflow=name):
                content = (
                    ROOT / ".github" / "workflows" / name
                ).read_text(encoding="utf-8")
                self.assertIn("  workflow_dispatch:", content)


if __name__ == "__main__":
    unittest.main()
