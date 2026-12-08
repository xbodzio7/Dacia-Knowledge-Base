from __future__ import annotations

import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class DataProductsV110AcceleratedReleaseContractTest(unittest.TestCase):
    def test_accelerated_policy_is_canonical_and_documented(self) -> None:
        state = json.loads((ROOT / "project/state.json").read_text(encoding="utf-8"))
        policy = state["execution_policy"]
        self.assertEqual(policy["mode"], "accelerated_milestone_closure")
        self.assertTrue(policy["focused_tests_during_development"])
        self.assertTrue(policy["full_quality_on_final_head"])
        self.assertTrue(policy["batch_mechanical_repairs"])
        self.assertTrue(policy["open_pr_after_package_stabilization"])
        self.assertEqual(
            policy["allow_multi_source_package"],
            "only_for_one_logical_closure_scope",
        )

        start_here = (ROOT / "project/START_HERE.md").read_text(encoding="utf-8")
        self.assertIn("ACCELERATED_MILESTONE_CLOSURE.md", start_here)

        self.assertIn("Mandatory cross-session continuity and no-repeat gate", start_here)
        self.assertIn("conversation-history retrieval capability", start_here)
        self.assertIn("complete_reuse", start_here)
        self.assertIn("Section 18", start_here)
        self.assertIn("standing execution choice is `GITHUB-FIRST`", start_here)
        self.assertIn("Do not use Work/Codex, Git Bash, terminal commands", start_here)

        workflow_profiles = (
            ROOT / "project/WORKFLOW_PROFILES.md"
        ).read_text(encoding="utf-8")
        self.assertIn("Mandatory history-aware fast-resume preflight", workflow_profiles)
        self.assertIn("recent relevant project conversations", workflow_profiles)
        self.assertIn("Repository evidence is authoritative", workflow_profiles)

        session_state = (
            ROOT / "project/SESSION_STATE.md"
        ).read_text(encoding="utf-8")
        self.assertIn("Mandatory history-aware resume rule", session_state)
        self.assertIn("every `kontynuuj`", session_state)

        continuity = (
            ROOT / "project/SESSION_CONTINUITY.md"
        ).read_text(encoding="utf-8")
        self.assertIn("Latest verified checkpoint", continuity)
        self.assertIn("48153554705", continuity)
        self.assertIn("c82ea20af6236c4fa34b5fd1ca2c07b3f6b6bb93", continuity)

        failure_prevention = (
            ROOT / "project/SESSION_FAILURE_PREVENTION.md"
        ).read_text(encoding="utf-8")
        self.assertIn("## 18. Mandatory no-repeat", failure_prevention)
        self.assertIn("Conversation history is mandatory supplemental context", failure_prevention)
        closeout = failure_prevention.split("## 19. Mandatory state and documentation close-out", 1)[-1]
        for required in (
            "project/state.json",
            "project/STATE_SUMMARY.md",
            "project/SESSION_CONTINUITY.md",
            "project/SESSION_STATE.md",
            "exact-head",
            "After merge",
            "project-state --check",
            "documentation-baseline --check",
            "ACTION_REQUIRED",
        ):
            self.assertIn(required, closeout)

        acceleration = (
            ROOT / "project/DATA_COMPLETION_ACCELERATION.md"
        ).read_text(encoding="utf-8")
        self.assertIn("## 9. Mandatory no-repeat", acceleration)
        self.assertIn("zero-input dispatch", acceleration)

        maintainer = (
            ROOT / "project/AUTONOMOUS_MAINTAINER.md"
        ).read_text(encoding="utf-8")
        self.assertIn("## Accelerated milestone closure mode", maintainer)

        decision = (ROOT / "project/DECISIONS.md").read_text(encoding="utf-8")
        self.assertIn("## D-ACC-001 — Accelerated milestone closure mode", decision)

    def test_release_notes_include_interface_repairs(self) -> None:
        release_source = (
            ROOT / "tools/reporting/data_product_release.py"
        ).read_text(encoding="utf-8")
        self.assertIn('elif version == "1.10.0":', release_source)
        self.assertIn("forced dark theme", release_source)
        self.assertIn("two-axis sticky comparison grid", release_source)
        self.assertIn("grouped commercial grade choices", release_source)

    def test_current_interface_repair_contract_remains_present(self) -> None:
        selection_html = (
            ROOT / "tools/reporting/configuration_shortlist_selection_html.py"
        ).read_text(encoding="utf-8")
        self.assertIn("Interface repair v1.6", selection_html)
        self.assertIn("position:sticky;top:0", selection_html)
        self.assertIn("position:sticky;left:0", selection_html)
        self.assertIn("--parameter-column:280px", selection_html)
        self.assertIn("--data-column:260px", selection_html)


if __name__ == "__main__":
    unittest.main()
