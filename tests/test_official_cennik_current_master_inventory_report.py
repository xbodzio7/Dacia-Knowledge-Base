from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from official_cennik_current_master_inventory_report import (  # noqa: E402
    REPORT_ID,
    build_report,
    render_markdown,
)


class CurrentCennikMasterInventoryReportTests(unittest.TestCase):
    def test_six_family_inventory_uses_current_source_codes(self) -> None:
        report = build_report(
            ROOT,
            base_commit_sha="a" * 40,
            generated_at="2026-12-26T19:00:00+00:00",
        )
        self.assertEqual(report["report_metadata"]["report_id"], REPORT_ID)
        self.assertEqual(report["report_metadata"]["base_commit_sha"], "a" * 40)
        self.assertEqual(report["report_metadata"]["status"], "needs_review")
        coverage = report["coverage"]
        self.assertEqual(coverage["model_families"], 6)
        self.assertEqual(coverage["source_configuration_links"], 64)
        self.assertEqual(coverage["catalogue_price_rows"], 44)
        self.assertEqual(coverage["commercial_mappings"], 506)
        self.assertEqual(coverage["scalar_observations"], 616)
        self.assertEqual(coverage["availability_observations"], 860)
        self.assertEqual(coverage["value_ranges"], 21)
        self.assertEqual(len(coverage["by_source"]), 6)

    def test_completed_analyses_are_carried_forward_not_rebuilt(self) -> None:
        report = build_report(ROOT, base_commit_sha="b" * 40)
        prior = report["prior_completed_evidence"]
        self.assertEqual(prior["exact_fact_ledger"]["facts"], 2278)
        self.assertFalse(prior["exact_fact_ledger"]["recomputed"])
        self.assertEqual(prior["catalogue_price_comparison"]["matched"], 75)
        self.assertFalse(prior["catalogue_price_comparison"]["recomputed"])
        self.assertEqual(prior["exact_fact_ledger"]["master_writes"], 0)

    def test_named_residuals_have_explicit_dispositions_and_evidence(self) -> None:
        report = build_report(ROOT, base_commit_sha="c" * 40)
        residuals = report["findings"][4:]
        self.assertGreaterEqual(len(residuals), 10)
        self.assertTrue(all(item.get("disposition") for item in residuals))
        self.assertTrue(all(item["evidence_refs"] for item in residuals))
        self.assertTrue(all(item["status"] == "needs_review" for item in residuals))

    def test_markdown_preserves_scope_and_snapshot(self) -> None:
        report = build_report(
            ROOT,
            base_commit_sha="d" * 40,
            generated_at="2026-12-26T19:00:00+00:00",
        )
        markdown = render_markdown(report)
        self.assertIn(f"Report ID: {REPORT_ID}", markdown)
        self.assertIn(f"Analysed commit: {'d' * 40}", markdown)
        self.assertIn("2,278/2,278", markdown)
        self.assertIn("75/75", markdown)
        self.assertIn("does not claim complete printed-cell reconciliation", markdown.lower())


if __name__ == "__main__":
    unittest.main()
