from __future__ import annotations

import unittest

from tools.dkb_ollama_candidate_batch_triage import summarize_reports


class OllamaCandidateBatchTriageTests(unittest.TestCase):
    def test_summary_aggregates_page_counts_and_stays_review_only(self):
        result = summarize_reports([
            {"summary": {"candidate_count": 3, "status_counts": {
                "already_present": 1, "mapped_needs_human_review": 2},
                "candidate_domain_counts": {"technical": 2, "equipment": 1}}},
            {"summary": {"candidate_count": 2, "status_counts": {
                "needs_attribute_review": 1, "mapped_needs_human_review": 1},
                "candidate_domain_counts": {"technical": 1, "leasing_finance": 1}}},
        ])
        self.assertEqual(result["candidate_count"], 5)
        self.assertEqual(result["status_counts"], {
            "already_present": 1,
            "mapped_needs_human_review": 3,
            "needs_attribute_review": 1,
        })
        self.assertEqual(result["candidate_domain_counts"], {"equipment": 1, "leasing_finance": 1, "technical": 3})
        self.assertEqual(result["importable_count"], 0)
        self.assertFalse(result["master_data_mutated"])
        self.assertFalse(result["import_spec_created"])
        self.assertTrue(result["human_review_required"])


if __name__ == "__main__":
    unittest.main()
