import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "data/reporting/dacia_portfolio_missing_data_backlog_refresh_20261211_001.json"


class PortfolioMissingDataBacklogRefreshTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = json.loads(REPORT.read_text(encoding="utf-8"))

    def test_portfolio_denominators_and_gap_counts(self):
        summary = self.report["summary"]
        self.assertEqual(summary["portfolio_active_configuration_count"], 105)
        self.assertEqual(summary["unique_scoped_configuration_count"], 95)
        self.assertEqual(summary["scoped_configuration_count"], 102)
        self.assertEqual(summary["completeness_scope_count"], 25)
        self.assertEqual(summary["unique_missing_technical_slot_count"], 25)
        self.assertEqual(summary["unique_missing_equipment_slot_count"], 10)

    def test_all_ranked_source_groups_are_exhausted(self):
        self.assertEqual(len(self.report["exhausted_source_candidates"]), 7)
        self.assertEqual(self.report["summary"]["eligible_candidate_count"], 0)
        self.assertFalse(self.report["decision"]["repeat_searches_authorized"])

    def test_unscoped_and_separately_assessed_configurations_are_preserved(self):
        self.assertEqual(len(self.report["unscoped_configurations"]), 4)
        self.assertEqual(len(self.report["separately_excluded_bigster_configurations"]), 6)
        self.assertEqual(len(self.report["portfolio_assessments"]), 2)

    def test_next_package_uses_existing_sandero_brochure_source(self):
        nxt = self.report["decision"]["next_package"]
        self.assertEqual(nxt["package_id"], "sandero_brochure_gap_closure_20261212_001")
        self.assertEqual(nxt["source_code"], "src_pl_sandero_brochure_20260202")
        self.assertEqual(nxt["status"], "planned")


if __name__ == "__main__":
    unittest.main()
