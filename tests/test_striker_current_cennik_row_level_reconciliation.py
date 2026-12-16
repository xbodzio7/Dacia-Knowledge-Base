from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from striker_current_cennik_row_level_reconciliation import reconcile  # noqa: E402


class StrikerCurrentCennikRowLevelReconciliationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.result = reconcile(ROOT)

    def test_retained_non_price_facts_have_expected_scope(self) -> None:
        self.assertEqual(self.result["status"], "pass")
        self.assertEqual(self.result["totals"]["facts_compared"], 1247)
        self.assertEqual(self.result["totals"]["exact_matches"], 1247)
        self.assertEqual(self.result["totals"]["master_mutations"], 0)
        self.assertEqual(self.result["totals"]["pdf_operations"], 0)

    def test_each_fact_category_is_an_exact_single_master_match(self) -> None:
        expected = {
            "equipment_availability": 682,
            "priced_options_and_packages": 121,
            "technical_scalars": 423,
            "technical_ranges": 21,
        }
        self.assertEqual(
            {item["category"]: item["expected_rows"] for item in self.result["categories"]},
            expected,
        )
        self.assertTrue(all(item["all_exactly_matched"] for item in self.result["categories"]))

    def test_semantic_deferrals_remain_explicit(self) -> None:
        deferrals = self.result["semantic_deferrals"]
        self.assertEqual(len(deferrals), 3)
        self.assertTrue(any(item["item"] == "literal P marker" for item in deferrals))
        self.assertTrue(any("95/96" in item["item"] for item in deferrals))
        self.assertTrue(any(item["page"] == 7 for item in deferrals))


if __name__ == "__main__":
    unittest.main()
