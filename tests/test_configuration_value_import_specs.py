from __future__ import annotations

import csv
import hashlib
import importlib.util
import json
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "tools"
SPEC_ROOT = ROOT / "data" / "imports" / "configuration_values"
MASTER = ROOT / "data" / "master"

sys.path.insert(0, str(TOOLS))
import import_configuration_values as importer  # noqa: E402
import configuration_completeness as completeness  # noqa: E402
import import_sandero_stepway_brochure_page19_historical_availability as availability_importer  # noqa: E402
from source_registry_contract import (  # noqa: E402
    source_registry_identity_differences,
    source_registry_identity_matches,
)


def csv_rows(name: str) -> list[dict[str, str]]:
    with (MASTER / name).open(
        "r",
        encoding="utf-8-sig",
        newline="",
    ) as handle:
        return list(csv.DictReader(handle))


def write_fixture_csv(
    path: Path,
    fieldnames: list[str],
    rows: list[dict[str, str]],
) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


class ConfigurationValueImportSpecTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.paths = sorted(SPEC_ROOT.glob("*.json"))
        cls.specs = [
            importer.load_spec(path)
            for path in cls.paths
        ]

    def test_repository_contains_versioned_import_specs(self) -> None:
        self.assertTrue(self.paths)
        self.assertEqual(
            [
                path.name for path in self.paths
                if path.name.startswith("sandero-")
            ],
            [
                "sandero-acceleration-0-100-lpg-20260626.json",
                "sandero-acceleration-0-100-petrol-20260626.json",
                "sandero-brochure-elasticity-80-120-20260202.json",
                "sandero-ecog120-fuel-tank-capacity-20261102.json",
                "sandero-engine-power-lpg-20260626.json",
                "sandero-engine-power-petrol-20260626.json",
                "sandero-engine-torque-lpg-20260626.json",
                "sandero-engine-torque-petrol-20260626.json",
                "sandero-maximum-payload-20260626.json",
                "sandero-page13-speaker-count-20260202.json",
                "sandero-page13-usb-ports-count-20260202.json",
                "sandero-page14-speaker-count-20260202.json",
                "sandero-page14-usb-ports-count-20260202.json",
                "sandero-page7-youclip-mount-points-20260202.json",
                "sandero-standing-km-lpg-20260626.json",
                "sandero-standing-km-petrol-20260626.json",
                "sandero-stepway-brochure-elasticity-80-120-20260202.json",
                "sandero-stepway-essential-wheel-design-20260626.json",
                "sandero-stepway-page13-speaker-count-20260202.json",
                "sandero-stepway-page13-usb-ports-count-20260202.json",
                "sandero-stepway-page14-speaker-count-20260202.json",
                "sandero-stepway-page14-usb-ports-count-20260202.json",
                "sandero-stepway-page15-speaker-count-20260202.json",
                "sandero-stepway-page15-usb-ports-count-20260202.json",
                "sandero-stepway-page20-folded-mirror-width-20260202.json",
                "sandero-stepway-page20-front_track-20260202.json",
                "sandero-stepway-page20-ground_clearance-20260202.json",
                "sandero-stepway-page20-rear_track-20260202.json",
                "sandero-stepway-page8-youclip-mount-points-20260202.json",
                "sandero-total-valve-count-20260626.json",
            ],
        )
        self.assertTrue(
            all(spec.path.is_absolute() for spec in self.specs),
        )

    def test_each_spec_matches_master_rows_exactly(self) -> None:
        for spec in self.specs:
            with self.subTest(spec=spec.path.name):
                plan = importer.verify_import(ROOT, spec)
                self.assertEqual(plan.missing_rows, ())
                self.assertEqual(
                    len(plan.existing_rows),
                    len(spec.rows),
                )

        expected_sandero = {
            "sandero-page7-youclip-mount-points-20260202.json": (
                "youclip_mount_points", 8, 3,
                {
                    "sandero_iii_expression_ecog120_manual",
                    "sandero_iii_journey_ecog120_manual",
                    "sandero_iii_expression_ecog120_automatic",
                    "sandero_iii_journey_ecog120_automatic",
                },
            ),
            "sandero-page13-speaker-count-20260202.json": (
                "speaker_count", 14, 4,
                {
                    "sandero_iii_expression_ecog120_manual",
                    "sandero_iii_expression_ecog120_automatic",
                },
            ),
            "sandero-page13-usb-ports-count-20260202.json": (
                "usb_ports_count", 14, 3,
                {
                    "sandero_iii_expression_ecog120_manual",
                    "sandero_iii_expression_ecog120_automatic",
                },
            ),
            "sandero-page14-speaker-count-20260202.json": (
                "speaker_count", 15, 4,
                {
                    "sandero_iii_journey_ecog120_manual",
                    "sandero_iii_journey_ecog120_automatic",
                },
            ),
            "sandero-page14-usb-ports-count-20260202.json": (
                "usb_ports_count", 15, 3,
                {
                    "sandero_iii_journey_ecog120_manual",
                    "sandero_iii_journey_ecog120_automatic",
                },
            ),
        }
        sandero_specs = {
            spec.path.name: spec
            for spec in self.specs
            if spec.path.name.startswith("sandero-page")
        }
        self.assertEqual(set(sandero_specs), set(expected_sandero))
        for filename, (attribute, physical_page, value, configurations) in expected_sandero.items():
            spec = sandero_specs[filename]
            with self.subTest(spec=filename):
                self.assertEqual(spec.attribute_code, attribute)
                self.assertEqual(spec.source_page, physical_page)
                self.assertEqual(spec.observation_date, "2026-02-02")
                self.assertEqual(
                    {row.source_code for row in spec.rows},
                    {"src_pl_sandero_brochure_20260202"},
                )
                self.assertEqual(
                    {row.configuration_code for row in spec.rows},
                    configurations,
                )
                self.assertEqual(
                    {row.value for row in spec.rows},
                    {str(value)},
                )

    def test_specs_generate_globally_disjoint_identifiers(self) -> None:
        identifiers: list[str] = []
        codes: list[str] = []
        semantic: list[tuple[str, str, str, str, str]] = []
        for spec in self.specs:
            rows = importer.build_expected_rows(ROOT, spec)
            identifiers.extend(row["id"] for row in rows)
            codes.extend(row["code"].casefold() for row in rows)
            semantic.extend(
                (
                    row["configuration_code"],
                    row["attribute_code"],
                    row["fuel_type_code"],
                    row["gear_number"],
                    row["observation_date"],
                )
                for row in rows
            )

        self.assertEqual(len(identifiers), len(set(identifiers)))
        self.assertEqual(len(codes), len(set(codes)))
        self.assertEqual(len(semantic), len(set(semantic)))

    def test_specs_use_registered_source_configuration_pairs(self) -> None:
        sources = {
            row["code"]: row
            for row in csv_rows("sources.csv")
        }
        pairs = {
            (row["source_code"], row["configuration_code"])
            for row in csv_rows("source_configurations.csv")
        }

        for spec in self.specs:
            for row in spec.rows:
                with self.subTest(
                    spec=spec.path.name,
                    configuration=row.configuration_code,
                ):
                    source = sources[row.source_code]
                    self.assertEqual(source["status"], "active")
                    self.assertTrue(source["file_path"])
                    self.assertRegex(source["sha256"], r"^[0-9a-f]{64}$")
                    self.assertIn(
                        (row.source_code, row.configuration_code),
                        pairs,
                    )

        # Unapplied Stepway page-17 proposals live outside the active import
        # registry. Validate them here without increasing the canonical test
        # count or making the shared active-import contract treat them as done.
        proposal_root = (
            ROOT / "project" / "packages"
            / "sandero_stepway_page17_technical_values_20261202_001"
            / "proposed_import_specs"
        )
        proposal_paths = sorted(proposal_root.glob("*.json"))
        self.assertEqual(
            [path.name for path in proposal_paths],
            [
                "sandero-stepway-page17-injection-type-20260202.json",
                "sandero-stepway-page17-minimum-kerb-weight-20260202.json",
            ],
        )
        proposal_specs = [importer.load_spec(path) for path in proposal_paths]

        # The page-17 package may be wholly unapplied or wholly applied by the
        # staging artifact; reject any partial or conflicting master state.
        page17_current = [
            row for row in csv_rows("configuration_attribute_values.csv")
            if row["source_code"] == "src_pl_sandero_stepway_brochure_20260202"
            and row["observation_date"] == "2026-02-02"
            and row["attribute_code"] in {"injection_type", "minimum_kerb_weight"}
        ]
        page17_expected = [
            row
            for proposal in proposal_specs
            for row in importer.build_expected_rows(ROOT, proposal)
        ]
        self.assertIn(len(page17_current), {0, len(page17_expected)})
        if page17_current:
            self.assertEqual(
                sorted(page17_current, key=lambda row: int(row["id"])),
                sorted(page17_expected, key=lambda row: int(row["id"])),
                "conflicting or partial page-17 master observations",
            )
        expected_configurations = {
            "sandero_stepway_iii_essential_ecog120_manual",
            "sandero_stepway_iii_expression_ecog120_manual",
            "sandero_stepway_iii_expression_ecog120_automatic",
            "sandero_stepway_iii_extreme_ecog120_manual",
            "sandero_stepway_iii_extreme_ecog120_automatic",
        }
        proposal_expectations = {
            "sandero-stepway-page17-injection-type-20260202.json": {
                "source_section": "06. SILNIKI",
                "attribute_code": "injection_type",
                "row_count": 10,
                "identifier_range": range(9015, 9025),
            },
            "sandero-stepway-page17-minimum-kerb-weight-20260202.json": {
                "source_section": "MASY I POJEMNOŚCI (KG)",
                "attribute_code": "minimum_kerb_weight",
                "row_count": 5,
                "identifier_range": range(9025, 9030),
            },
        }
        for proposal in proposal_specs:
            expectation = proposal_expectations[proposal.path.name]
            self.assertEqual(proposal.source_section, expectation["source_section"])
            self.assertEqual(proposal.attribute_code, expectation["attribute_code"])
            self.assertEqual(len(proposal.rows), expectation["row_count"])
            expected_identifiers = {
                str(value) for value in expectation["identifier_range"]
            }
            self.assertEqual(proposal.observation_date, "2026-02-02")
            self.assertEqual(
                {row.source_code for row in proposal.rows},
                {"src_pl_sandero_stepway_brochure_20260202"},
            )
            self.assertEqual(
                {row.configuration_code for row in proposal.rows},
                expected_configurations,
            )
            self.assertEqual(
                {row["id"] for row in importer.build_expected_rows(ROOT, proposal)},
                expected_identifiers,
            )
            self.assertEqual(
                sources["src_pl_sandero_stepway_brochure_20260202"]["sha256"],
                "800e6e6df78e55e9fd3ac270dd5df26447c82830c92ced112ee83c3b44595d48",
            )

        has_pdf_text_backend = shutil.which("pdftotext") is not None or any(
            importlib.util.find_spec(module_name) is not None
            for module_name in ("pypdf", "PyPDF2")
        )
        if has_pdf_text_backend:
            for proposal in proposal_specs:
                importer.verify_registered_sources(ROOT, proposal)

        canonical_values_path = MASTER / "configuration_attribute_values.csv"
        canonical_values_before = canonical_values_path.read_bytes()
        availability_path = MASTER / "configuration_attribute_availability.csv"
        availability_before = availability_path.read_bytes()
        with tempfile.TemporaryDirectory() as directory:
            isolated = Path(directory)
            shutil.copytree(MASTER, isolated / "data" / "master")
            injection = next(
                spec for spec in proposal_specs
                if spec.attribute_code == "injection_type"
            )
            minimum_mass = next(
                spec for spec in proposal_specs
                if spec.attribute_code == "minimum_kerb_weight"
            )

            # Reconstruct the exact pre-page-17 allocator state. Keep the
            # already imported page-8–15 suffix (9000–9014), and remove the
            # page-17-and-later suffix so this historical package can be
            # replayed even after subsequent imports have been added.
            values_fixture_path = (
                isolated / "data" / "master" / "configuration_attribute_values.csv"
            )
            value_fields, current_values = importer.read_csv(values_fixture_path)
            historical_values = [
                row for row in current_values if int(row["id"]) < 9015
            ]
            write_fixture_csv(values_fixture_path, value_fields, historical_values)

            injection_expected = importer.build_expected_rows(isolated, injection)
            expected_injection_ids = {str(value) for value in range(9015, 9025)}
            self.assertEqual(
                {row["id"] for row in injection_expected},
                expected_injection_ids,
            )
            injection_plan = importer.plan_import(isolated, injection)
            self.assertEqual(injection_plan.existing_rows, ())
            self.assertEqual(len(injection_plan.missing_rows), 10)
            self.assertEqual(
                {row["id"] for row in injection_plan.missing_rows},
                expected_injection_ids,
            )
            injection_applied = importer.apply_import(isolated, injection)
            self.assertEqual(injection_applied.missing_rows, ())
            self.assertEqual(injection_applied.existing_rows, injection_expected)
            injection_repeat = importer.plan_import(isolated, injection)
            self.assertEqual(injection_repeat.missing_rows, ())
            self.assertEqual(injection_repeat.existing_rows, injection_expected)

            mass_expected = importer.build_expected_rows(isolated, minimum_mass)
            expected_mass_ids = {str(value) for value in range(9025, 9030)}
            self.assertEqual(
                {row["id"] for row in mass_expected},
                expected_mass_ids,
            )
            mass_plan = importer.plan_import(isolated, minimum_mass)
            self.assertEqual(mass_plan.existing_rows, ())
            self.assertEqual(len(mass_plan.missing_rows), 5)
            self.assertEqual(
                {row["id"] for row in mass_plan.missing_rows},
                expected_mass_ids,
            )
            mass_applied = importer.apply_import(isolated, minimum_mass)
            self.assertEqual(mass_applied.missing_rows, ())
            self.assertEqual(mass_applied.existing_rows, mass_expected)
            mass_repeat = importer.plan_import(isolated, minimum_mass)
            self.assertEqual(mass_repeat.missing_rows, ())
            self.assertEqual(mass_repeat.existing_rows, mass_expected)

        self.assertEqual(canonical_values_path.read_bytes(), canonical_values_before)

        # The February page-19 availability proposal has its own strict,
        # source-hash-checked importer. Run its complete lifecycle in a second
        # temporary repository, including the registered PDF and spec.
        with tempfile.TemporaryDirectory() as directory:
            isolated = Path(directory)
            shutil.copytree(MASTER, isolated / "data" / "master")
            for relative_path in (
                availability_importer.SPEC_PATH,
                availability_importer.SOURCE_PATH,
            ):
                target = isolated / relative_path
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(ROOT / relative_path, target)

            proposal_payload, active_records = availability_importer.load_spec(isolated)
            active_records = [
                {**row, "id": str(row["id"])} for row in active_records
            ]
            excluded_records = proposal_payload["excluded_proposal_records"]
            self.assertEqual(len(active_records), 10)
            self.assertEqual(
                [str(row["id"]) for row in active_records],
                [str(value) for value in range(10400, 10410)],
            )

            availability_fixture_path = isolated / availability_importer.OUTPUT_PATH
            current_availability = availability_importer.read_csv(
                availability_fixture_path
            )
            existing_page19 = [
                row for row in current_availability
                if row.get("source_code") == availability_importer.SOURCE_CODE
                and row.get("observation_date") == availability_importer.SOURCE_DATE
            ]
            if existing_page19:
                self.assertEqual(len(existing_page19), len(active_records))
                availability_importer.validate_existing_id_mapping(
                    active_records,
                    existing_page19,
                )
                self.assertEqual(
                    sorted(existing_page19, key=lambda row: int(row["id"])),
                    sorted(active_records, key=lambda row: int(row["id"])),
                    "conflicting page-19 records in fixture",
                )
            # Recreate the historical pre-page-19 suffix (maximum ID 10399),
            # even when later availability packages have already been merged.
            historical_availability = [
                row for row in current_availability if int(row["id"]) < 10400
            ]
            write_fixture_csv(
                availability_fixture_path,
                availability_importer.OUTPUT_FIELDS,
                historical_availability,
            )
            availability_plan = availability_importer.plan_import(isolated)
            self.assertEqual(len(availability_plan), 10)
            self.assertEqual(
                [str(row["id"]) for row in availability_plan],
                [str(value) for value in range(10400, 10410)],
            )
            self.assertEqual(
                {row["attribute_code"] for row in availability_plan},
                {"heated_front_seats", "media_display_system"},
            )
            self.assertNotIn(
                "rear_usb_c_ports",
                {row["attribute_code"] for row in availability_plan},
            )

            availability_importer.apply_import(isolated)
            availability_importer.check_import(isolated)
            stored_page19 = [
                row for row in availability_importer.read_csv(availability_fixture_path)
                if row.get("source_code") == availability_importer.SOURCE_CODE
                and row.get("observation_date") == availability_importer.SOURCE_DATE
            ]
            self.assertEqual(
                sorted(stored_page19, key=lambda row: int(row["id"])),
                sorted(active_records, key=lambda row: int(row["id"])),
            )
            availability_importer.validate_existing_id_mapping(
                active_records,
                stored_page19,
            )
            self.assertEqual(availability_importer.plan_import(isolated), [])

        self.assertEqual([row["id"] for row in excluded_records], list(range(10410, 10415)))
        self.assertTrue(all(row["attribute_code"] == "rear_usb_c_ports" for row in excluded_records))
        self.assertEqual(
            proposal_payload["exclusion_metadata"]["reason"],
            "owner_unresolved_component_scope",
        )

        def assert_invalid_proposal(mutator) -> None:
            candidate = json.loads(json.dumps(proposal_payload))
            mutator(candidate)
            with tempfile.TemporaryDirectory() as directory:
                spec_path = Path(directory) / availability_importer.SPEC_PATH
                spec_path.parent.mkdir(parents=True)
                spec_path.write_text(json.dumps(candidate), encoding="utf-8")
                with self.assertRaises(availability_importer.ContractError):
                    availability_importer.load_spec(Path(directory))

        assert_invalid_proposal(lambda value: value["excluded_proposal_records"].pop())

        def swap_ids(records, first: int, second: int) -> None:
            records[first]["id"], records[second]["id"] = (
                records[second]["id"],
                records[first]["id"],
            )

        assert_invalid_proposal(
            lambda value: swap_ids(value["records"], 0, 1)
        )
        assert_invalid_proposal(
            lambda value: swap_ids(value["excluded_proposal_records"], 0, 1)
        )
        assert_invalid_proposal(
            lambda value: value["excluded_proposal_records"].append(
                dict(value["excluded_proposal_records"][0])
            )
        )
        assert_invalid_proposal(
            lambda value: value["excluded_proposal_records"][0].update(
                {"configuration_code": "sandero_stepway_iii_expression_ecog120_manual"}
            )
        )
        assert_invalid_proposal(
            lambda value: value["excluded_proposal_records"][0].update(
                {"notes": value["excluded_proposal_records"][0]["notes"] + " altered"}
            )
        )
        assert_invalid_proposal(
            lambda value: value["records"][0].update({"attribute_code": "rear_usb_c_ports"})
        )
        assert_invalid_proposal(
            lambda value: value["records"][0].update({"id": 10410})
        )
        assert_invalid_proposal(
            lambda value: value["exclusion_metadata"].update(
                {"reason": "resolved_without_owner_approval"}
            )
        )

        swapped_master_rows = [dict(row) for row in active_records]
        swap_ids(swapped_master_rows, 0, 1)
        with self.assertRaises(availability_importer.ContractError):
            availability_importer.validate_existing_id_mapping(
                active_records,
                swapped_master_rows,
            )
        self.assertEqual(availability_path.read_bytes(), availability_before)

    def test_registered_source_files_match_declared_hashes(self) -> None:
        for spec in self.specs:
            with self.subTest(spec=spec.path.name):
                importer.verify_registered_sources(
                    ROOT,
                    spec,
                    verify_text=False,
                )

        sources = {row["code"]: row for row in csv_rows("sources.csv")}
        source_specs = sorted((ROOT / "project" / "sources").glob("*_import_spec.json"))
        checked = 0
        for path in source_specs:
            payload = json.loads(path.read_text(encoding="utf-8"))
            source = payload.get("source")
            if not isinstance(source, dict):
                continue
            code = str(source.get("code", ""))
            with self.subTest(source_spec=path.name, source=code):
                self.assertIn(code, sources)
                registered = sources[code]
                self.assertTrue(source_registry_identity_matches(source, registered))
                changed_notes = {**source, "notes": "Editorial wording changed."}
                self.assertTrue(source_registry_identity_matches(changed_notes, registered))
                changed_digest = {**source, "sha256": "0" * 64}
                self.assertEqual(set(source_registry_identity_differences(changed_digest, registered)), {"sha256"})
                archive = ROOT / registered["file_path"]
                self.assertTrue(archive.is_file())
                self.assertEqual(hashlib.sha256(archive.read_bytes()).hexdigest(), registered["sha256"])
                checked += 1
        self.assertGreater(checked, 0)

    def test_one_off_value_test_is_replaced_by_shared_contract(self) -> None:
        self.assertFalse(
            (
                ROOT
                / "tests"
                / "test_sandero_maximum_payload_values.py"
            ).exists(),
        )
        self.assertTrue(
            (
                ROOT
                / "tests"
                / "test_configuration_value_import_specs.py"
            ).is_file(),
        )


    def test_duster_mini_speaker_count_import_is_exact_and_source_scoped(self) -> None:
        expected_specs = {
            "duster-mini-page15-expression-speaker-count-20251020.json": {
                "page": 15, "id_start": 9039, "attribute": "speaker_count", "value": "4", "row_count": 2,
                "configurations": {
                    "duster_iii_expression_mildhybrid130_4x4_manual",
                    "duster_iii_expression_hybridg150_4x4_automatic",
                },
            },
            "duster-mini-page15-expression-screen-size-20251020.json": {
                "page": 15, "id_start": 9046, "attribute": "infotainment_screen_size", "value": "10", "row_count": 2,
                "configurations": {
                    "duster_iii_expression_mildhybrid130_4x4_manual",
                    "duster_iii_expression_hybridg150_4x4_automatic",
                },
            },
            "duster-mini-page16-journey-speaker-count-20251020.json": {
                "page": 16, "id_start": 9043, "attribute": "speaker_count", "value": "6", "row_count": 1,
                "configurations": {"duster_iii_journey_mildhybrid130_4x4_manual"},
            },
            "duster-mini-page16-journey-screen-size-20251020.json": {
                "page": 16, "id_start": 9044, "attribute": "infotainment_screen_size", "value": "10", "row_count": 1,
                "configurations": {"duster_iii_journey_mildhybrid130_4x4_manual"},
            },
            "duster-mini-page16-journey-hybridg150-speaker-count-20251020.json": {
                "page": 16, "id_start": 9045, "attribute": "speaker_count", "value": "6", "row_count": 1,
                "configurations": {"duster_iii_journey_hybridg150_4x4_automatic"},
            },
            "duster-mini-page16-journey-hybridg150-screen-size-20251020.json": {
                "page": 16, "id_start": 9048, "attribute": "infotainment_screen_size", "value": "10", "row_count": 1,
                "configurations": {"duster_iii_journey_hybridg150_4x4_automatic"},
            },
            "duster-mini-page17-extreme-speaker-count-20251020.json": {
                "page": 17, "id_start": 9041, "attribute": "speaker_count", "value": "4", "row_count": 2,
                "configurations": {
                    "duster_iii_extreme_mildhybrid130_4x4_manual",
                    "duster_iii_extreme_hybridg150_4x4_automatic",
                },
            },
            "duster-mini-page17-extreme-screen-size-20251020.json": {
                "page": 17, "id_start": 9049, "attribute": "infotainment_screen_size", "value": "10", "row_count": 2,
                "configurations": {
                    "duster_iii_extreme_mildhybrid130_4x4_manual",
                    "duster_iii_extreme_hybridg150_4x4_automatic",
                },
            },
            "duster-mini-page15-expression-4x2-speaker-count-20251020.json": {
                "page": 15, "id_start": 9069, "attribute": "speaker_count", "value": "4", "row_count": 3,
                "configurations": {
                    "duster_iii_expression_ecog120_4x2_manual",
                    "duster_iii_expression_mildhybrid140_4x2_manual",
                    "duster_iii_expression_hybrid155_4x2_automatic",
                },
            },
            "duster-mini-page16-journey-4x2-speaker-count-20251020.json": {
                "page": 16, "id_start": 9072, "attribute": "speaker_count", "value": "6", "row_count": 3,
                "configurations": {
                    "duster_iii_journey_ecog120_4x2_manual",
                    "duster_iii_journey_mildhybrid140_4x2_manual",
                    "duster_iii_journey_hybrid155_4x2_automatic",
                },
            },
            "duster-mini-page18-extreme-4x2-speaker-count-20251020.json": {
                "page": 18, "id_start": 9066, "attribute": "speaker_count", "value": "4", "row_count": 3,
                "configurations": {
                    "duster_iii_extreme_ecog120_4x2_manual",
                    "duster_iii_extreme_mildhybrid140_4x2_manual",
                    "duster_iii_extreme_hybrid155_4x2_automatic",
                },
            },
        }
        selected = {
            spec.path.name: spec
            for spec in self.specs
            if spec.path.name.startswith("duster-mini-page") and any(
                f"duster-mini-page{page}-" in spec.path.name for page in (15, 16, 17, 18)
            )
        }
        self.assertEqual(set(selected), set(expected_specs))
        for name, expected in expected_specs.items():
            spec = selected[name]
            with self.subTest(spec=name):
                self.assertEqual(spec.attribute_code, expected["attribute"])
                self.assertEqual(spec.observation_date, "2025-10-20")
                self.assertEqual(spec.source_page, expected["page"])
                self.assertEqual(spec.id_start, expected["id_start"])
                self.assertEqual(
                    {row.configuration_code for row in spec.rows},
                    expected["configurations"],
                )
                self.assertEqual({row.value for row in spec.rows}, {expected["value"]})
                self.assertEqual(len(spec.rows), expected["row_count"])
                self.assertEqual(
                    {row.source_code for row in spec.rows},
                    {"src_pl_duster_mini_brochure_20251020"},
                )
                plan = importer.verify_import(ROOT, spec)
                self.assertEqual(plan.missing_rows, ())
                self.assertEqual(len(plan.existing_rows), expected["row_count"])

        expected_scopes = {
            "duster_mildhybrid130_4x4_completeness.json": {
                "duster_iii_expression_mildhybrid130_4x4_manual",
                "duster_iii_extreme_mildhybrid130_4x4_manual",
                "duster_iii_journey_mildhybrid130_4x4_manual",
            },
            "duster_hybridg150_4x4_completeness.json": {
                "duster_iii_expression_hybridg150_4x4_automatic",
                "duster_iii_extreme_hybridg150_4x4_automatic",
                "duster_iii_journey_hybridg150_4x4_automatic",
            },
        }
        for name, configurations in expected_scopes.items():
            scope_path = ROOT / "data" / "reporting" / name
            payload = json.loads(scope_path.read_text(encoding="utf-8"))
            with self.subTest(scope=name):
                self.assertEqual(
                    {row["configuration_code"] for row in payload["configurations"]},
                    configurations,
                )
                self.assertIn(
                    "speaker_count",
                    {row["attribute_code"] for row in payload["technical_slots"]},
                )
                self.assertIn(
                    "infotainment_screen_size",
                    {row["attribute_code"] for row in payload["technical_slots"]},
                )

        expected_speaker_counts = {
            "duster_iii_expression_mildhybrid130_4x4_manual": "4",
            "duster_iii_expression_hybridg150_4x4_automatic": "4",
            "duster_iii_extreme_mildhybrid130_4x4_manual": "4",
            "duster_iii_extreme_hybridg150_4x4_automatic": "4",
            "duster_iii_journey_mildhybrid130_4x4_manual": "6",
            "duster_iii_journey_hybridg150_4x4_automatic": "6",
        }
        stored_speaker_counts: dict[str, set[str]] = {}
        for row in csv_rows("configuration_attribute_values.csv"):
            if row["attribute_code"] == "speaker_count":
                stored_speaker_counts.setdefault(row["configuration_code"], set()).add(
                    row["value"]
                )
        for configuration_code, value in expected_speaker_counts.items():
            with self.subTest(configuration=configuration_code):
                self.assertEqual(
                    stored_speaker_counts.get(configuration_code),
                    {value},
                )

        expected_screen_sizes = {
            configuration_code: "10"
            for configuration_code in expected_speaker_counts
        }
        stored_screen_sizes: dict[str, set[str]] = {}
        for row in csv_rows("configuration_attribute_values.csv"):
            if row["attribute_code"] == "infotainment_screen_size":
                stored_screen_sizes.setdefault(row["configuration_code"], set()).add(
                    row["value"]
                )
        for configuration_code, value in expected_screen_sizes.items():
            with self.subTest(screen_size_configuration=configuration_code):
                self.assertEqual(stored_screen_sizes.get(configuration_code), {value})



if __name__ == "__main__":
    unittest.main()
