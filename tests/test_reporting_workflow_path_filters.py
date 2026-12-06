from __future__ import annotations

import unittest
from pathlib import Path


REPOSITORY = Path(__file__).resolve().parents[1]
REPORTING_WORKFLOWS = (
    ".github/workflows/jogger-hybrid155-automatic-reporting.yml",
    ".github/workflows/sandero-stepway-ecog120-automatic-reporting.yml",
    ".github/workflows/jogger-ecog120-automatic-reporting.yml",
    ".github/workflows/jogger-tce110-manual-reporting.yml",
    ".github/workflows/jogger-ecog120-manual-reporting.yml",
    ".github/workflows/sandero-ecog120-manual-reporting.yml",
    ".github/workflows/configuration-selection-export.yml",
    ".github/workflows/configuration-comparison-html.yml",
    ".github/workflows/configuration-comparison-bundle.yml",
    ".github/workflows/configuration-comparison-workbook.yml",
    ".github/workflows/configuration-shortlist.yml",
    ".github/workflows/configuration-shortlist-html.yml",
    ".github/workflows/data-product-release.yml",
    ".github/workflows/data-product-release-download.yml",
)
EXPECTED_PATHS = (
    '".github/workflows/**"',
    '".github/actions/**"',
    '"assets/**"',
    '"data/**"',
    '"project/guides/**"',
    '"project/sources/**"',
    '"tests/**"',
    '"tools/**"',
    '"README.md"',
    '"CHANGELOG.md"',
    '"requirements*.txt"',
    '"pyproject.toml"',
    '"setup.cfg"',
    '"tox.ini"',
)


class ReportingWorkflowPathFilterTests(unittest.TestCase):
    def test_all_non_required_reporting_workflows_use_the_same_safe_input_scope(self) -> None:
        for relative_path in REPORTING_WORKFLOWS:
            with self.subTest(workflow=relative_path):
                workflow = (REPOSITORY / relative_path).read_text(encoding="utf-8")
                self.assertIn("  pull_request:\n    paths:\n", workflow)
                self.assertNotIn("paths-ignore:", workflow)
                for expected in EXPECTED_PATHS:
                    self.assertIn(f"      - {expected}\n", workflow)
                self.assertIn("  workflow_dispatch:", workflow)

    def test_six_required_status_check_workflows_remain_unfiltered(self) -> None:
        for relative_path in (
            ".github/workflows/quality.yml",
            ".github/workflows/repository-baselines.yml",
        ):
            with self.subTest(workflow=relative_path):
                workflow = (REPOSITORY / relative_path).read_text(encoding="utf-8")
                self.assertIn("  pull_request:\n", workflow)
                self.assertNotRegex(
                    workflow,
                    r"(?m)^  pull_request:\n(?:    .+\n|      .+\n)*?    paths:",
                )


if __name__ == "__main__":
    unittest.main()
