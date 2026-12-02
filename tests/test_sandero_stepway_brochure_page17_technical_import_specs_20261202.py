from __future__ import annotations

import csv
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from tools.import_configuration_values import apply_import, load_spec, plan_import

ROOT = Path(__file__).resolve().parents[1]
SOURCE_CODE = "src_pl_sandero_stepway_brochure_20260202"
SOURCE_SHA256 = "800e6e6df78e55e9fd3ac270dd5df26447c82830c92ced112ee83c3b44595d48"
CONFIGURATIONS = (
    "sandero_stepway_iii_essential_ecog120_manual",
    "sandero_stepway_iii_expression_ecog120_manual",
    "sandero_stepway_iii_expression_ecog120_automatic",
    "sandero_stepway_iii_extreme_ecog120_manual",
    "sandero_stepway_iii_extreme_ecog120_automatic",
)
SPEC_ROOT = ROOT / "project/packages/sandero_stepway_page17_technical_values_20261202_001/proposed_import_specs"
INJECTION_SPEC = SPEC_ROOT / "sandero-stepway-page17-injection-type-20260202.json"
MASS_SPEC = SPEC_ROOT / "sandero-stepway-page17-minimum-kerb-weight-20260202.json"


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def isolated_repository(tmp_path: Path) -> Path:
    shutil.copytree(ROOT / "data/master", tmp_path / "data/master")
    return tmp_path


class StepwayPage17TechnicalImportSpecTests(unittest.TestCase):
    def test_specs_are_bound_to_the_exact_brochure_and_five_configs(self) -> None:
        sources = read_rows(ROOT / "data/master/sources.csv")
        source = next(row for row in sources if row["code"] == SOURCE_CODE)
        self.assertEqual(source["sha256"], SOURCE_SHA256)
        self.assertEqual(source["document_date"], "2026-02-02")
        self.assertEqual(source["status"], "active")

        links = {
            row["configuration_code"]
            for row in read_rows(ROOT / "data/master/source_configurations.csv")
            if row["source_code"] == SOURCE_CODE
        }
        self.assertEqual(links, set(CONFIGURATIONS))

        for path in (INJECTION_SPEC, MASS_SPEC):
            payload = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(payload["source_page"], 17)
            self.assertEqual(payload["observation_date"], "2026-02-02")
            self.assertEqual({row["source_code"] for row in payload["rows"]}, {SOURCE_CODE})
            self.assertEqual({row["configuration_code"] for row in payload["rows"]}, set(CONFIGURATIONS))

    def test_injection_spec_has_ten_fuel_specific_rows_and_valid_enum_values(self) -> None:
        spec = load_spec(INJECTION_SPEC)
        plan = plan_import(ROOT, spec)
        self.assertEqual(spec.attribute_code, "injection_type")
        self.assertEqual(len(plan.expected_rows), 10)
        self.assertEqual(len(plan.missing_rows), 10)
        self.assertFalse(plan.existing_rows)

        expected = {
            (configuration, "petrol"): "direct_injection"
            for configuration in CONFIGURATIONS
        }
        expected.update({
            (configuration, "lpg"): "port_injection"
            for configuration in CONFIGURATIONS
        })
        actual = {
            (row["configuration_code"], row["fuel_type_code"]): row["value"]
            for row in plan.expected_rows
        }
        self.assertEqual(actual, expected)
        self.assertEqual(
            {row["id"] for row in plan.expected_rows},
            {str(value) for value in range(8985, 8995)},
        )
        self.assertTrue(all(row["source_code"] == SOURCE_CODE for row in plan.expected_rows))

    def test_minimum_kerb_weight_preserves_later_configurator_observations(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repository = isolated_repository(Path(directory))
            # The second proposal is contiguous after the first. Simulate the
            # first import only in an isolated temporary master copy.
            apply_import(repository, load_spec(INJECTION_SPEC))
            spec = load_spec(MASS_SPEC)
            plan = plan_import(repository, spec)
            self.assertEqual(spec.attribute_code, "minimum_kerb_weight")
            self.assertEqual(len(plan.expected_rows), 5)
            self.assertEqual(len(plan.missing_rows), 5)
            self.assertFalse(plan.existing_rows)

            expected = {
                configuration: "1222" if configuration.endswith("_automatic") else "1194"
                for configuration in CONFIGURATIONS
            }
            actual = {
                row["configuration_code"]: row["value"]
                for row in plan.expected_rows
            }
            self.assertEqual(actual, expected)
            self.assertEqual(
                {row["id"] for row in plan.expected_rows},
                {str(value) for value in range(8995, 9000)},
            )

            master = read_rows(repository / "data/master/configuration_attribute_values.csv")
            later = [
                row for row in master
                if row["configuration_code"] in CONFIGURATIONS
                and row["attribute_code"] == "minimum_kerb_weight"
                and row["observation_date"] == "2026-08-09"
            ]
            self.assertEqual(len(later), 5)
            self.assertEqual({row["value"] for row in later}, {"1273", "1284", "1305", "1285", "1308"})
            self.assertTrue(all(row["source_code"].startswith("src_pl_cfgpdf_") for row in later))

    def test_proposals_do_not_mutate_canonical_master_and_ids_are_sequential(self) -> None:
        canonical_path = ROOT / "data/master/configuration_attribute_values.csv"
        original = read_rows(canonical_path)
        with tempfile.TemporaryDirectory() as directory:
            repository = isolated_repository(Path(directory))
            injection = load_spec(INJECTION_SPEC)
            injection_plan = plan_import(repository, injection)
            self.assertEqual(len(injection_plan.missing_rows), 10)
            self.assertFalse(injection_plan.existing_rows)

            # Sequential ID allocation is checked without changing canonical master.
            apply_import(repository, injection)
            mass_plan = plan_import(repository, load_spec(MASS_SPEC))
            self.assertEqual(len(mass_plan.missing_rows), 5)
            self.assertEqual(
                {row["id"] for row in mass_plan.missing_rows},
                {str(value) for value in range(8995, 9000)},
            )

        canonical = read_rows(canonical_path)
        self.assertEqual(canonical, original)
        self.assertEqual(max(int(row["id"]) for row in canonical), 8984)


if __name__ == "__main__":
    unittest.main()
