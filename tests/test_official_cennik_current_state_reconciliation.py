from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from official_cennik_current_master_inventory_report import build_report, render_markdown  # noqa: E402
from official_cennik_current_state_reconciliation import (  # noqa: E402
    EXPECTED_PAGE_COUNTS,
    NAMED_DEFERRALS,
    PAGE_EVIDENCE,
    _evidence_fingerprints,
    validate_page_evidence,
)
from official_cennik_current_source_preflight import validate as validate_source_preflight  # noqa: E402


class OfficialCennikCurrentStateReconciliationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.manifest = json.loads(
            (ROOT / "data/source_intake/official_cennik_source_priority_20261215.json")
            .read_text(encoding="utf-8")
        )

    def test_every_current_source_has_exact_physical_page_coverage(self) -> None:
        current = self.manifest["current_sources"]
        self.assertEqual(len(current), 6)
        self.assertEqual(set(PAGE_EVIDENCE), {item["source_code"] for item in current})
        self.assertEqual(set(EXPECTED_PAGE_COUNTS), set(PAGE_EVIDENCE))
        for source in current:
            code = source["source_code"]
            expected = EXPECTED_PAGE_COUNTS[code]
            self.assertEqual(
                sorted(PAGE_EVIDENCE[code]),
                list(range(1, expected + 1)),
                code,
            )
        preflight = validate_source_preflight(ROOT)
        self.assertEqual(preflight["status"], "pass", preflight["errors"])
        self.assertEqual(preflight["current_source_count"], 6)
        page_evidence = validate_page_evidence(ROOT, self.manifest)
        self.assertEqual(page_evidence["status"], "pass", page_evidence["errors"])
        self.assertEqual(page_evidence["sources_checked"], 6)
        self.assertEqual(page_evidence["physical_pages_covered"], 51)
        jogger = next(
            item for item in page_evidence["sources"]
            if item["source_code"] == "src_pl_jogger_price_my26_20261208"
        )
        self.assertEqual(jogger["actual_page_count"], 9)
        self.assertEqual(
            [page["page"] for page in jogger["pages"] if page["disposition"] != "reused_text_identical_page_from_20261102_source"],
            [1, 9],
        )

    def test_prior_receipt_records_completed_analyses_without_recomputing(self) -> None:
        receipt = json.loads(
            (ROOT / "data/source_intake/dacia_my26_prior_analysis_receipt_51999034361.json")
            .read_text(encoding="utf-8")
        )
        self.assertEqual(receipt["retained_results"]["exact_fact_ledger"]["facts_compared"], 2278)
        self.assertEqual(receipt["retained_results"]["exact_fact_ledger"]["disposition_counts"], {"already_correct": 2278})
        self.assertEqual(receipt["retained_results"]["catalogue_price_comparison"]["facts_compared"], 75)
        self.assertEqual(receipt["retained_results"]["catalogue_price_comparison"]["disposition_counts"], {"already_correct": 75})
        self.assertEqual(receipt["reuse_policy"]["mismatch_result"], "blocked_prior_receipt_fingerprint_mismatch")
        self.assertIn("build_exact_fact_ledger", receipt["reuse_policy"]["never_automatically_call"])
        self.assertIn("compare_retained_catalogue_prices", receipt["reuse_policy"]["never_automatically_call"])

    def test_every_page_points_to_existing_retained_evidence(self) -> None:
        for code, pages in PAGE_EVIDENCE.items():
            for page, (_disposition, report_paths) in pages.items():
                with self.subTest(source_code=code, page=page):
                    self.assertTrue(report_paths)
                    for report_path in report_paths:
                        self.assertTrue((ROOT / report_path).is_file(), report_path)
        bigster_code = "src_pl_bigster_price_my26_20261102"
        revalidation = "data/reporting/bigster_my26_20261102_hybrid155_voltage_impact_revalidation_20261216_001.json"
        self.assertIn(revalidation, PAGE_EVIDENCE[bigster_code][6][1])
        fingerprints = _evidence_fingerprints(ROOT, PAGE_EVIDENCE[bigster_code][6][1])
        self.assertEqual({item["path"] for item in fingerprints}, set(PAGE_EVIDENCE[bigster_code][6][1]))
        for item in fingerprints:
            self.assertEqual(len(item["sha256"]), 64)
            self.assertEqual(len(item["git_blob_sha"]), 40)

        inventory = build_report(ROOT, base_commit_sha="a" * 40, generated_at="2026-12-26T19:00:00+00:00")
        self.assertEqual(inventory["coverage"]["model_families"], 6)
        self.assertEqual(inventory["coverage"]["source_configuration_links"], 65)
        self.assertEqual(inventory["coverage"]["catalogue_price_rows"], 44)
        self.assertEqual(inventory["coverage"]["commercial_mappings"], 506)
        self.assertEqual(inventory["coverage"]["scalar_observations"], 616)
        self.assertEqual(inventory["coverage"]["availability_observations"], 860)
        self.assertEqual(inventory["coverage"]["value_ranges"], 21)
        self.assertFalse(inventory["prior_completed_evidence"]["exact_fact_ledger"]["recomputed"])
        self.assertFalse(inventory["prior_completed_evidence"]["catalogue_price_comparison"]["recomputed"])
        self.assertIn("2,278/2,278", render_markdown(inventory))


    def test_semantic_deferrals_are_explicit_and_non_blocking(self) -> None:
        self.assertTrue(NAMED_DEFERRALS)
        self.assertTrue(all(item["blocking"] is False for item in NAMED_DEFERRALS))
        self.assertTrue(
            any(item["model"] == "Bigster" and item.get("page") == 7 for item in NAMED_DEFERRALS)
        )
        self.assertTrue(
            any(
                item["model"] == "Jogger"
                and "elasticity" in item["item"]
                and item.get("page") == 9
                for item in NAMED_DEFERRALS
            )
        )
        self.assertEqual(len(NAMED_DEFERRALS), 6)
        self.assertTrue(all(item["blocking"] is False for item in NAMED_DEFERRALS))


if __name__ == "__main__":
    unittest.main()
