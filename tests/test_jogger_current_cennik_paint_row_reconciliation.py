from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from jogger_current_cennik_paint_row_reconciliation import reconcile  # noqa: E402


class JoggerCurrentCennikPaintRowReconciliationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.result = reconcile(ROOT)

    def test_all_retained_current_source_paint_mappings_match_master(self) -> None:
        self.assertEqual(self.result["status"], "pass")
        self.assertEqual(self.result["expected_rows"], 12)
        self.assertEqual(self.result["actual_rows"], 12)
        self.assertEqual(self.result["totals"]["exact_matches"], 12)

    def test_source_identity_and_temporal_role_are_verified(self) -> None:
        self.assertTrue(self.result["source_registry_valid"])
        self.assertTrue(self.result["temporal_manifest_valid"])
        self.assertTrue(self.result["contract_valid"])

    def test_comparison_is_read_only_and_fully_fingerprinted(self) -> None:
        self.assertEqual(self.result["totals"]["master_mutations"], 0)
        self.assertEqual(self.result["totals"]["pdf_operations"], 0)
        self.assertEqual(len(self.result["input_fingerprints"]), 4)
        self.assertTrue(all(item["sha256"] and item["git_blob_sha"] for item in self.result["input_fingerprints"]))
        self.assertEqual(len(self.result["dispositions"]), 12)
        self.assertTrue(all(item["status"] == "already_correct" for item in self.result["dispositions"]))
        self.assertTrue(all(item["candidate_count"] == item["exact_match_count"] == 1 for item in self.result["dispositions"]))


if __name__ == "__main__":
    unittest.main()
