from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from duster_current_cennik_option_mapping_reconciliation import reconcile  # noqa: E402


class DusterCurrentCennikOptionMappingReconciliationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.result = reconcile(ROOT)

    def test_all_retained_current_source_option_mappings_match_master(self) -> None:
        self.assertEqual(self.result["status"], "pass")
        self.assertEqual(self.result["expected_rows"], 64)
        self.assertEqual(self.result["actual_rows"], 64)
        self.assertEqual(self.result["totals"]["exact_matches"], 64)

    def test_comparison_is_read_only_and_fully_fingerprinted(self) -> None:
        self.assertEqual(self.result["totals"]["master_mutations"], 0)
        self.assertEqual(self.result["totals"]["pdf_operations"], 0)
        self.assertEqual(len(self.result["input_fingerprints"]), 2)
        self.assertTrue(all(item["sha256"] and item["git_blob_sha"] for item in self.result["input_fingerprints"]))

    def test_every_fact_has_one_exact_master_row(self) -> None:
        self.assertEqual(len(self.result["dispositions"]), 64)
        self.assertTrue(all(item["status"] == "already_correct" for item in self.result["dispositions"]))
        self.assertTrue(all(item["candidate_count"] == item["exact_match_count"] == 1 for item in self.result["dispositions"]))


if __name__ == "__main__":
    unittest.main()
