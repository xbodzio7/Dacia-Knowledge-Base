from __future__ import annotations

import csv
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from tools import existing_configuration_missing_data_analysis as analysis

ROOT = Path(__file__).resolve().parents[1]
OFFICIAL_WEB_SOURCE = "src_pl_sandero_official_web_configurations_20260723"


class ExistingConfigurationMissingDataAnalysisTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.payload = analysis.collect(ROOT)

    def test_report_has_stable_contract(self) -> None:
        self.assertEqual(self.payload["version"], 3)
        self.assertEqual(self.payload["as_of"], analysis.DEFAULT_ANALYSIS_AS_OF)
        self.assertEqual(
            self.payload["kind"],
            "existing_configuration_missing_data_analysis",
        )
        summary = self.payload["summary"]
        self.assertGreater(summary["active_configuration_count"], 0)
        self.assertGreater(summary["completeness_scope_count"], 0)
        self.assertGreater(summary["scoped_configuration_count"], 0)
        self.assertEqual(
            summary["candidate_count"],
            summary["exhausted_source_candidate_count"]
            + summary["eligible_candidate_count"],
        )
        self.assertGreaterEqual(summary["exhausted_source_candidate_count"], 1)
        self.assertEqual(summary["eligible_candidate_count"], 0)
        self.assertEqual(summary["exhausted_source_candidate_count"], summary["candidate_count"])
        self.assertIsNone(self.payload["selected_next_package"])
        self.assertEqual(summary["separately_assessed_configuration_count"], 10)
        self.assertEqual(summary["portfolio_scope_assessment_count"], 2)
        self.assertEqual(summary["portfolio_active_configuration_count"], 96)
        self.assertEqual(summary["excluded_active_configuration_count"], 6)
        self.assertEqual(summary["unscoped_active_configuration_count"], 4)
        self.assertEqual(
            summary["unique_scoped_configuration_count"]
            + summary["unscoped_active_configuration_count"]
            + summary["excluded_active_configuration_count"],
            summary["portfolio_active_configuration_count"],
        )
        self.assertEqual(
            set(summary["unscoped_active_configuration_codes"]),
            {
                "sandero_iii_expression_hybrid155_automatic",
                "sandero_iii_journey_hybrid155_automatic",
                "sandero_stepway_iii_expression_hybrid155_automatic",
                "sandero_stepway_iii_extreme_hybrid155_automatic",
            },
        )
        active_codes = {
            row["code"]
            for row in analysis.rows(ROOT / "data" / "master" / "configurations.csv")
            if row.get("status") == "active"
        }
        self.assertTrue(
            all(item["configuration_code"] in active_codes for item in self.payload["configurations"])
        )

        assessments = {
            item["assessment_id"]: item
            for item in self.payload["portfolio_scope_assessments"]
        }
        sandero = assessments["sandero_hybrid155_source_scoped"]
        self.assertEqual(
            sandero["status"],
            "source_scoped_with_deferred_dimension_review",
        )
        self.assertEqual(len(sandero["configurations"]), 4)
        self.assertEqual(sandero["expected_technical_slots"], 100)
        self.assertEqual(sandero["source_matched_technical_slots"], 100)
        self.assertEqual(sandero["missing_technical_slots"], [])
        self.assertEqual(sandero["expected_equipment_attributes"], 285)
        self.assertEqual(sandero["source_matched_equipment_attributes"], 285)
        self.assertEqual(sandero["missing_equipment_attributes"], [])
        self.assertEqual(
            sandero["deferred_source_evidence"]["status"],
            "deferred_exact_configuration_mapping_review",
        )
        sandero_by_code = {
            item["configuration_code"]: item
            for item in sandero["configurations"]
        }
        expected_scopes = {
            "sandero_iii_expression_hybrid155_automatic": (30, 72),
            "sandero_iii_journey_hybrid155_automatic": (30, 70),
            "sandero_stepway_iii_expression_hybrid155_automatic": (20, 73),
            "sandero_stepway_iii_extreme_hybrid155_automatic": (20, 70),
        }
        for code, (technical_count, equipment_count) in expected_scopes.items():
            item = sandero_by_code[code]
            self.assertEqual(item["expected_technical_slots"], technical_count)
            self.assertEqual(item["source_matched_technical_slots"], technical_count)
            self.assertEqual(item["missing_technical_slots"], [])
            self.assertEqual(item["expected_equipment_attributes"], equipment_count)
            self.assertEqual(item["source_matched_equipment_attributes"], equipment_count)
            self.assertEqual(item["missing_equipment_attributes"], [])
            self.assertEqual(len(item["source_scopes"]), 2)
            self.assertEqual(
                [scope["effective_from"] for scope in item["source_scopes"]],
                ["2026-08-11", "2026-11-02"],
            )
            self.assertTrue(
                all(not scope["missing_technical_slots"] for scope in item["source_scopes"])
            )
            self.assertTrue(
                all(not scope["missing_equipment_attributes"] for scope in item["source_scopes"])
            )

        bigster = assessments["bigster_20261001_automatic_exclusions"]
        self.assertEqual(bigster["status"], "separate_review_only")
        self.assertIn("Do sprawdzenia", bigster["hdc_disposition"])
        self.assertEqual(len(bigster["configurations"]), 6)
        for item in bigster["configurations"]:
            self.assertEqual(item["technical_value_rows"], 37)
            self.assertEqual(item["distinct_technical_attributes"], 34)
            self.assertEqual(item["expected_technical_slots"], 37)
            self.assertEqual(item["source_matched_technical_slots"], 37)
            self.assertEqual(item["missing_technical_slots"], [])
            self.assertEqual(item["expected_equipment_attributes"], 94)
            self.assertEqual(item["source_matched_equipment_attributes"], 94)
            self.assertEqual(item["missing_equipment_attributes"], [])

    def test_missing_slots_are_not_negative_and_candidates_are_ranked(self) -> None:
        for item in self.payload["configurations"]:
            self.assertGreaterEqual(item["missing_technical"], 0)
            self.assertGreaterEqual(item["missing_equipment"], 0)
            self.assertLessEqual(
                item["missing_technical"],
                item["expected_technical"],
            )
            self.assertLessEqual(
                item["missing_equipment"],
                item["expected_equipment"],
            )
        impacts = [
            item["weighted_impact"]
            for item in self.payload["ranked_candidates"]
        ]
        self.assertEqual(impacts, sorted(impacts, reverse=True))

        # Gear is an observation dimension, not part of semantic slot identity.
        missing = {
            (item["configuration_code"], slot["attribute_code"], slot["fuel_type_code"])
            for item in self.payload["configurations"]
            for slot in item["missing_technical_slots"]
        }
        expected_covered = {
            ("sandero_iii_expression_ecog120_automatic", "elasticity_80_120", "lpg"),
            ("sandero_iii_expression_ecog120_automatic", "elasticity_80_120", "petrol"),
            ("sandero_iii_journey_ecog120_automatic", "elasticity_80_120", "lpg"),
            ("sandero_iii_journey_ecog120_automatic", "elasticity_80_120", "petrol"),
            ("sandero_stepway_iii_expression_ecog120_automatic", "elasticity_80_120", "lpg"),
            ("sandero_stepway_iii_expression_ecog120_automatic", "elasticity_80_120", "petrol"),
            ("sandero_stepway_iii_extreme_ecog120_automatic", "elasticity_80_120", "lpg"),
            ("sandero_stepway_iii_extreme_ecog120_automatic", "elasticity_80_120", "petrol"),
            ("sandero_iii_essential_tce100_manual", "elasticity_80_120", "petrol"),
            ("sandero_iii_expression_tce100_manual", "elasticity_80_120", "petrol"),
            ("sandero_iii_journey_tce100_manual", "elasticity_80_120", "petrol"),
            ("sandero_stepway_iii_essential_tce110_manual", "elasticity_80_120", "petrol"),
            ("sandero_stepway_iii_expression_tce110_manual", "elasticity_80_120", "petrol"),
            ("sandero_stepway_iii_extreme_tce110_manual", "elasticity_80_120", "petrol"),
        }
        self.assertTrue(expected_covered.isdisjoint(missing))

    def test_exhausted_sources_remain_visible_but_cannot_be_selected(self) -> None:
        exhausted = [
            item
            for item in self.payload["ranked_candidates"]
            if item["selection_status"] == analysis.EXHAUSTED_CLASSIFICATION
        ]
        self.assertTrue(exhausted)
        self.assertTrue(all(item["source_review_path"] for item in exhausted))
        official_web = next(
            item
            for item in exhausted
            if item["source_code"] == OFFICIAL_WEB_SOURCE
        )
        self.assertEqual(
            official_web["source_review_path"],
            "sandero_official_web_source_gap_review.json",
        )
        self.assertIsNone(self.payload["selected_next_package"])
        self.assertEqual(self.payload["summary"]["eligible_candidate_count"], 0)
        self.assertEqual(
            self.payload["summary"]["exhausted_source_candidate_count"],
            self.payload["summary"]["candidate_count"],
        )

    def test_technical_slots_already_present_in_availability_are_not_missing(self) -> None:
        with (ROOT / "data/master/configuration_attribute_availability.csv").open(
            encoding="utf-8-sig", newline=""
        ) as handle:
            availability = {
                (row["configuration_code"], row["attribute_code"])
                for row in csv.DictReader(handle)
            }
        for item in self.payload["configurations"]:
            for slot in item["missing_technical_slots"]:
                if not slot["fuel_type_code"] and not slot["gear_number"]:
                    self.assertNotIn(
                        (item["configuration_code"], slot["attribute_code"]),
                        availability,
                        msg=(
                            "An attribute already present in availability must not "
                            "also be reported as a missing technical value: "
                            f"{item['configuration_code']} / {slot['attribute_code']}"
                        ),
                    )

    def test_not_applicable_slots_are_not_reported_missing(self) -> None:
        for item in self.payload["configurations"]:
            self.assertGreaterEqual(item["classified_not_applicable"], 0)
            technical = {
                (
                    slot["attribute_code"],
                    slot["fuel_type_code"],
                )
                for slot in item["missing_technical_slots"]
            }
            self.assertEqual(len(technical), item["missing_technical"])
            self.assertEqual(
                len(set(item["missing_equipment_attributes"])),
                item["missing_equipment"],
            )

    def test_configuration_specific_not_applicable_applies_across_overlapping_scopes(
        self,
    ) -> None:
        target_codes = {
            "sandero_stepway_iii_expression_ecog120_automatic",
            "sandero_stepway_iii_extreme_ecog120_automatic",
        }
        rows = [
            item for item in self.payload["configurations"]
            if item["configuration_code"] in target_codes
        ]
        global_rows = [
            item for item in rows
            if item["scope_file"] == "configuration_completeness.json"
        ]
        automatic_rows = [
            item for item in rows
            if item["scope_file"] == "sandero_stepway_ecog120_automatic_completeness.json"
        ]
        self.assertEqual(len(global_rows), 2)
        self.assertEqual(len(automatic_rows), 2)
        for item in global_rows + automatic_rows:
            self.assertEqual(item["expected_equipment"], 68)
            self.assertEqual(item["classified_not_applicable"], 1)
            self.assertNotIn("gear_shift_indicator", item["missing_equipment_attributes"])

        manual_row = next(
            item for item in self.payload["configurations"]
            if item["configuration_code"] == "sandero_stepway_iii_expression_ecog120_manual"
            and item["scope_file"] == "configuration_completeness.json"
        )
        self.assertEqual(manual_row["expected_equipment"], 69)
        self.assertEqual(manual_row["classified_not_applicable"], 0)

        unique_not_applicable = set()
        reporting = ROOT / "data" / "reporting"
        for path in sorted(reporting.glob("*_completeness.json")):
            scope = json.loads(path.read_text(encoding="utf-8"))
            scope_codes = [
                ref if isinstance(ref, str) else str(ref.get("configuration_code", ""))
                for ref in scope.get("configurations", [])
            ]
            not_applicable = scope.get("not_applicable", {})
            if not isinstance(not_applicable, dict):
                continue
            for domain in ("technical", "equipment"):
                for item in not_applicable.get(domain, []):
                    key = analysis.slot_key(item)
                    codes = (
                        [str(item["configuration_code"])]
                        if isinstance(item, dict) and item.get("configuration_code")
                        else scope_codes
                    )
                    for code in codes:
                        unique_not_applicable.add((code, domain, *key))
        self.assertEqual(
            self.payload["summary"]["classified_not_applicable_count"],
            len(unique_not_applicable),
        )

    def test_future_striker_price_only_scope_is_excluded_from_historical_analysis(self) -> None:
        scope_path = ROOT / "data/reporting/striker_my26_catalogue_completeness.json"
        scope = json.loads(scope_path.read_text(encoding="utf-8"))
        self.assertEqual(scope["effective_from"], "2026-11-02")
        historical = analysis.collect(ROOT, scope_as_of_value="2026-08-01")
        self.assertFalse(
            any(
                item["configuration_code"].startswith("striker_")
                for item in historical["configurations"]
            )
        )

        current = analysis.collect(ROOT)
        self.assertEqual(current["as_of"], analysis.DEFAULT_ANALYSIS_AS_OF)
        self.assertTrue(
            any(
                item["configuration_code"].startswith("striker_")
                for item in current["configurations"]
            )
        )
        current_summary = current["summary"]
        self.assertGreater(
            current_summary["completeness_scope_count"],
            historical["summary"]["completeness_scope_count"],
        )
        self.assertEqual(
            current_summary["unique_missing_technical_slot_count"],
            len({
                (
                    item["configuration_code"],
                    slot["attribute_code"],
                    slot["fuel_type_code"],
                )
                for item in current["configurations"]
                for slot in item["missing_technical_slots"]
            }),
        )
        self.assertEqual(
            current_summary["unique_missing_equipment_slot_count"],
            len({
                (item["configuration_code"], attribute)
                for item in current["configurations"]
                for attribute in item["missing_equipment_attributes"]
            }),
        )
        self.assertGreaterEqual(
            current_summary["portfolio_active_configuration_count"],
            current_summary["unique_scoped_configuration_count"],
        )

        # Missing report-level temporal metadata must not pull future
        # source-linked configurations into an earlier historical snapshot.
        with tempfile.TemporaryDirectory() as temporary:
            temporary_root = Path(temporary)
            shutil.copytree(ROOT / "data" / "master", temporary_root / "data" / "master")
            shutil.copytree(ROOT / "data" / "reporting", temporary_root / "data" / "reporting")
            copied_scope = (
                temporary_root
                / "data"
                / "reporting"
                / "striker_my26_catalogue_completeness.json"
            )
            copied_payload = json.loads(copied_scope.read_text(encoding="utf-8"))
            copied_payload.pop("effective_from")
            copied_scope.write_text(
                json.dumps(copied_payload, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
            historical_without_report_date = analysis.collect(
                temporary_root,
                scope_as_of_value="2026-08-01",
            )
            self.assertFalse(
                any(
                    item["configuration_code"].startswith("striker_")
                    for item in historical_without_report_date["configurations"]
                )
            )

    def test_reports_only_regeneration_preserves_project_state_and_package(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            temporary_root = Path(temporary)
            shutil.copytree(
                ROOT / "data" / "master",
                temporary_root / "data" / "master",
            )
            shutil.copytree(
                ROOT / "data" / "reporting",
                temporary_root / "data" / "reporting",
            )
            shutil.copytree(
                ROOT / "project",
                temporary_root / "project",
            )
            # Provenance records the generator itself as an input, so the
            # isolated repository fixture must contain that tracked source.
            temporary_tools = temporary_root / "tools"
            temporary_tools.mkdir(parents=True, exist_ok=True)
            shutil.copy2(
                ROOT / "tools" / "existing_configuration_missing_data_analysis.py",
                temporary_tools / "existing_configuration_missing_data_analysis.py",
            )
            state_path = temporary_root / "project" / "state.json"
            package_path = (
                temporary_root
                / "project"
                / "packages"
                / "post-jogger-context-completeness-reanalysis-20260801.md"
            )
            state_before = state_path.read_bytes()
            package_before = package_path.read_bytes()

            payload = analysis.apply(
                temporary_root,
                update_project_state=False,
                generated_at="2026-11-28T18:00:00+00:00",
                base_commit_sha="a" * 40,
            )

            self.assertEqual(state_path.read_bytes(), state_before)
            self.assertEqual(package_path.read_bytes(), package_before)
            report_path = (
                temporary_root
                / "data"
                / "reporting"
                / "existing_configuration_missing_data_analysis.json"
            )
            markdown_path = (
                temporary_root
                / "data"
                / "reporting"
                / "existing_configuration_missing_data_analysis.md"
            )
            self.assertEqual(
                json.loads(report_path.read_text(encoding="utf-8")),
                payload,
            )
            self.assertEqual(
                markdown_path.read_text(encoding="utf-8"),
                analysis.render_markdown(payload),
            )

    def test_rendering_and_checked_outputs_are_deterministic(self) -> None:
        self.assertEqual(
            analysis.render_markdown(self.payload),
            analysis.render_markdown(analysis.collect(ROOT)),
        )
        report = (
            ROOT
            / "data/reporting/existing_configuration_missing_data_analysis.json"
        )
        markdown = (
            ROOT
            / "data/reporting/existing_configuration_missing_data_analysis.md"
        )
        self.assertTrue(report.is_file())
        self.assertTrue(markdown.is_file())
        document = json.loads(report.read_text(encoding="utf-8"))
        metadata_path = (
            ROOT
            / "data/reporting/existing_configuration_missing_data_analysis.metadata.json"
        )
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
        self.assertEqual(metadata["report_id"], analysis.REPORT_ID)
        self.assertEqual(
            {item["path"] for item in metadata["input_files"]},
            set(analysis.report_input_paths(ROOT)),
        )
        self.assertEqual(metadata["status"], "needs_review")
        self.assertIn("active configurations", metadata["review_note"])
        self.assertIn("HDC applicability interpretation remains Do sprawdzenia", metadata["deferral"])
        self.assertEqual(document, self.payload)
        self.assertEqual(
            markdown.read_text(encoding="utf-8"),
            analysis.render_markdown(self.payload),
        )
        self.assertTrue(analysis.check_outputs(ROOT))

        with tempfile.TemporaryDirectory() as temporary:
            temporary_root = Path(temporary)
            shutil.copytree(
                ROOT / "data" / "master",
                temporary_root / "data" / "master",
            )
            shutil.copytree(
                ROOT / "data" / "reporting",
                temporary_root / "data" / "reporting",
            )
            shutil.copytree(
                ROOT / "project",
                temporary_root / "project",
            )
            (temporary_root / "tools").mkdir(parents=True)
            shutil.copy2(
                ROOT / "tools" / "existing_configuration_missing_data_analysis.py",
                temporary_root
                / "tools"
                / "existing_configuration_missing_data_analysis.py",
            )
            state_path = temporary_root / "project" / "state.json"
            package_path = (
                temporary_root
                / "project"
                / "packages"
                / "post-jogger-context-completeness-reanalysis-20260801.md"
            )
            state_before = state_path.read_bytes()
            package_before = package_path.read_bytes()

            def snapshot_files() -> dict[str, bytes]:
                return {
                    path.relative_to(temporary_root).as_posix(): path.read_bytes()
                    for path in temporary_root.rglob("*")
                    if path.is_file()
                }

            before = snapshot_files()
            fixed_time = "2026-11-28T18:00:00+00:00"
            fixed_commit = "a" * 40
            analysis.apply(
                temporary_root,
                update_project_state=False,
                generated_at=fixed_time,
                base_commit_sha=fixed_commit,
            )
            first_json = (
                temporary_root
                / "data"
                / "reporting"
                / "existing_configuration_missing_data_analysis.json"
            ).read_bytes()
            first_markdown = (
                temporary_root
                / "data"
                / "reporting"
                / "existing_configuration_missing_data_analysis.md"
            ).read_bytes()
            first_metadata = (
                temporary_root
                / "data"
                / "reporting"
                / "existing_configuration_missing_data_analysis.metadata.json"
            ).read_bytes()

            self.assertEqual(state_path.read_bytes(), state_before)
            self.assertEqual(package_path.read_bytes(), package_before)
            after_first = snapshot_files()
            changed = {
                path for path in before
                if before[path] != after_first.get(path)
            }
            allowed_outputs = {
                "data/reporting/existing_configuration_missing_data_analysis.json",
                "data/reporting/existing_configuration_missing_data_analysis.md",
                "data/reporting/existing_configuration_missing_data_analysis.metadata.json",
            }
            self.assertTrue(changed)
            self.assertLessEqual(changed, allowed_outputs)
            self.assertTrue(analysis.check_outputs(temporary_root))

            analysis.apply(
                temporary_root,
                update_project_state=False,
                generated_at=fixed_time,
                base_commit_sha=fixed_commit,
            )
            self.assertEqual(
                (
                    temporary_root
                    / "data"
                    / "reporting"
                    / "existing_configuration_missing_data_analysis.json"
                ).read_bytes(),
                first_json,
            )
            self.assertEqual(
                (
                    temporary_root
                    / "data"
                    / "reporting"
                    / "existing_configuration_missing_data_analysis.md"
                ).read_bytes(),
                first_markdown,
            )
            self.assertEqual(
                (
                    temporary_root
                    / "data"
                    / "reporting"
                    / "existing_configuration_missing_data_analysis.metadata.json"
                ).read_bytes(),
                first_metadata,
            )
            self.assertEqual(state_path.read_bytes(), state_before)
            self.assertEqual(package_path.read_bytes(), package_before)
            self.assertEqual(snapshot_files(), after_first)


if __name__ == "__main__":
    unittest.main()
