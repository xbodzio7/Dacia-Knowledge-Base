from __future__ import annotations

import re
import sys
import unittest
from pathlib import Path


REPOSITORY = Path(__file__).resolve().parents[1]
TOOLS = REPOSITORY / "tools"
sys.path.insert(0, str(TOOLS))

import dkb  # noqa: E402


GUIDE_PATH = REPOSITORY / "project/guides/data-product-consumer-guide.md"
README_PATH = REPOSITORY / "README.md"
WORKFLOW_PATH = REPOSITORY / ".github/workflows/data-product-release-download.yml"


class DataProductConsumerGuideChecks(unittest.TestCase):
    def setUp(self) -> None:
        self.guide = GUIDE_PATH.read_text(encoding="utf-8")

    def test_guide_contains_complete_consumer_flow(self) -> None:
        required = (
            "data-product-release-download",
            "index.html",
            "configuration-shortlist.html",
            "configuration-comparison-workbook.xlsx",
            "comparison-bundle-manifest.json",
            "configuration-comparison-bundle",
            "data-product-workspace-verify",
            "data-product-release-manifest.json",
            "SHA256SUMS",
            "data-products-v1.21.0",
        )
        for value in required:
            with self.subTest(value=value):
                self.assertIn(value, self.guide)

    def test_every_documented_dkb_command_exists(self) -> None:
        commands = re.findall(
            r"python tools/dkb\.py ([a-z0-9-]+)",
            self.guide,
        )
        self.assertGreaterEqual(len(commands), 6)
        for command in commands:
            with self.subTest(command=command):
                self.assertIn(command, dkb.SCRIPT_COMMANDS)

    def test_guide_uses_explicit_immutable_versions(self) -> None:
        self.assertIn("--version 1.21.0", self.guide)
        self.assertIn("data-products-v1.21.0", self.guide)
        self.assertNotIn("--version latest", self.guide.lower())
        self.assertIn("Nie obsługuje mutowalnego aliasu `latest`", self.guide)

    def test_guide_preserves_read_only_and_data_boundaries(self) -> None:
        required = (
            "Weryfikator tylko odczytuje pliki",
            "nie naprawia uszkodzeń",
            "nie są generowane rankingi ani rekomendacje",
            "nie są inferowane brakujące wartości",
            "nie generuje par między zakresami",
        )
        for value in required:
            with self.subTest(value=value):
                self.assertIn(value, self.guide)

    def test_readme_links_the_consumer_guide(self) -> None:
        readme = README_PATH.read_text(encoding="utf-8")
        self.assertIn(
            "project/guides/data-product-consumer-guide.md",
            readme,
        )

    def test_release_download_workflow_runs_guide_checks(self) -> None:
        workflow = WORKFLOW_PATH.read_text(encoding="utf-8")
        self.assertIn("tests/data_product_consumer_guide_checks.py", workflow)
        self.assertIn("Run consumer guide checks", workflow)
        self.assertIn("contents: read", workflow)
        self.assertNotIn("contents: write", workflow)

        expected_paths = (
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
        reporting_workflows = (
            "jogger-hybrid155-automatic-reporting.yml",
            "sandero-stepway-ecog120-automatic-reporting.yml",
            "jogger-ecog120-automatic-reporting.yml",
            "jogger-ecog120-manual-reporting.yml",
            "sandero-ecog120-manual-reporting.yml",
            "configuration-selection-export.yml",
            "configuration-comparison-html.yml",
            "configuration-comparison-bundle.yml",
            "configuration-comparison-workbook.yml",
            "configuration-shortlist.yml",
            "configuration-shortlist-html.yml",
            "data-product-release.yml",
            "data-product-release-download.yml",
        )
        manual_only_historical_workflows = (
            "jogger-tce110-manual-reporting.yml",
        )
        for filename in reporting_workflows:
            with self.subTest(workflow=filename):
                candidate = (
                    REPOSITORY / ".github" / "workflows" / filename
                ).read_text(encoding="utf-8")
                self.assertIn("  pull_request:\n    paths:\n", candidate)
                self.assertNotIn("paths-ignore:", candidate)
                self.assertIn(f'      - ".github/workflows/{filename}"\n', candidate)
                for expected in expected_paths:
                    self.assertIn(f"      - {expected}\n", candidate)
                self.assertIn("  workflow_dispatch:", candidate)

        for filename in manual_only_historical_workflows:
            with self.subTest(manual_only_workflow=filename):
                candidate = (
                    REPOSITORY / ".github" / "workflows" / filename
                ).read_text(encoding="utf-8")
                self.assertNotIn("  pull_request:\\n", candidate)
                self.assertIn("  workflow_dispatch:", candidate)

        for filename in ("quality.yml", "repository-baselines.yml"):
            with self.subTest(required_workflow=filename):
                required = (
                    REPOSITORY / ".github" / "workflows" / filename
                ).read_text(encoding="utf-8")
                self.assertIn("  pull_request:\n", required)
                self.assertNotRegex(
                    required,
                    r"(?m)^  pull_request:\n(?:    .+\n|      .+\n)*?    paths:",
                )


if __name__ == "__main__":
    unittest.main()
