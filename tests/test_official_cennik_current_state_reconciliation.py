from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from official_cennik_exact_fact_ledger import build_exact_fact_ledger  # noqa: E402
from official_cennik_current_master_inventory_report import build_report, render_markdown  # noqa: E402
from official_cennik_current_state_reconciliation import (  # noqa: E402
    EXPECTED_PAGE_COUNTS,
    NAMED_DEFERRALS,
    PAGE_EVIDENCE,
    _evidence_fingerprints,
    compare_retained_catalogue_prices,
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

    def test_exact_fact_ledger_is_read_only_and_preserves_existing_price_comparison(self) -> None:
        ledger = build_exact_fact_ledger(ROOT, self.manifest)
        prices = compare_retained_catalogue_prices(ROOT)
        self.assertEqual(ledger["current_source_count"], 6)
        self.assertEqual(
            set(ledger["reused_technical_source_codes"]),
            {"src_pl_duster_price_my26_20260901", "src_pl_jogger_price_my26_20261102", "src_pl_bigster_price_my26_20261001"},
        )
        checks = {item["source_code"]: item for item in ledger["reused_technical_source_checks"]}
        self.assertTrue(checks["src_pl_jogger_price_my26_20261102"]["sha256_verified"])
        self.assertTrue(checks["src_pl_bigster_price_my26_20261001"]["sha256_verified"])
        self.assertEqual(
            checks["src_pl_duster_price_my26_20260901"]["status"],
            "sha256_recorded_archive_not_local",
        )
        self.assertTrue(ledger["read_only"])
        self.assertEqual(ledger["master_mutations"], 0)
        self.assertEqual(ledger["pdf_operations"], 0)
        # These two retained cennik equipment matrices omit source_code;
        # their exact filenames provide fixed, reviewed provenance.
        availability = ledger["disposition_counts_by_kind"]["configuration_attribute_availability"]
        self.assertEqual(availability, {"already_correct": 1246})
        self.assertEqual(ledger["facts_compared"], 2278)
        self.assertEqual(ledger["duplicate_spec_declarations_collapsed"], 0)
        self.assertEqual(prices["facts_compared"], 75)
        self.assertEqual(prices["disposition_counts"], {"already_correct": 75})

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
        comparison = compare_retained_catalogue_prices(ROOT)
        self.assertEqual(comparison["facts_compared"], 75)
        self.assertEqual(comparison["disposition_counts"], {"already_correct": 75})
        self.assertEqual(comparison["master_mutations"], 0)
        self.assertEqual(comparison["pdf_operations"], 0)
        spring = [item for item in comparison["dispositions"] if item["model"] == "Spring"]
        self.assertEqual(len(spring), 3)
        self.assertTrue(all(item["prior_disposition_is_stale"] for item in spring))
        self.assertEqual(len(comparison["not_machine_comparable_models"]), 0)
        self.assertIn("Bigster", comparison["machine_comparable_models"])
        self.assertIn("Sandero / Sandero Stepway", comparison["machine_comparable_models"])
        self.assertIn("Duster", comparison["machine_comparable_models"])
        self.assertIn("Jogger", comparison["machine_comparable_models"])
        unchanged = [
            item for item in comparison["dispositions"]
            if item["model"] in ("Duster", "Jogger")
            and item["prior_disposition"] in (
                "current_page_1_prices_confirmed_unchanged_vs_prior_source",
                "current_page_1_prices_confirmed_unchanged_vs_prior_edition",
            )
        ]
        self.assertEqual(len(unchanged), 27)
        duster_confirmations = [item for item in unchanged if item["model"] == "Duster"]
        jogger_confirmations = [item for item in unchanged if item["model"] == "Jogger"]
        self.assertEqual(len(duster_confirmations), 16)
        self.assertEqual(len(jogger_confirmations), 11)
        self.assertTrue(all(item.get("source_confirmation_date") == "2026-11-02" for item in duster_confirmations))
        self.assertTrue(all(item.get("source_confirmation_date") == "2026-12-08" for item in jogger_confirmations))
        new_jogger_prices = [
            item for item in comparison["dispositions"]
            if item["model"] == "Jogger" and item["prior_disposition"] == "new_current_configuration_price_imported"
        ]
        self.assertEqual(
            {(item["configuration_code"], item["amount"]) for item in new_jogger_prices},
            {
                ("jogger_expression_5seat_ecog120_automatic", 88950),
                ("jogger_expression_7seat_ecog120_automatic", 93450),
            },
        )


if __name__ == "__main__":
    unittest.main()
