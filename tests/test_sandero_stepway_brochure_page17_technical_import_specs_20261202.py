from __future__ import annotations

import csv
import json
from pathlib import Path

from tools.import_configuration_values import load_spec, plan_import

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
INJECTION_SPEC = ROOT / "data/imports/configuration_values/sandero-stepway-page17-injection-type-20260202.json"
MASS_SPEC = ROOT / "data/imports/configuration_values/sandero-stepway-page17-minimum-kerb-weight-20260202.json"


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def test_page17_specs_are_bound_to_the_exact_brochure_and_five_configs() -> None:
    sources = read_rows(ROOT / "data/master/sources.csv")
    source = next(row for row in sources if row["code"] == SOURCE_CODE)
    assert source["sha256"] == SOURCE_SHA256
    assert source["document_date"] == "2026-02-02"
    assert source["status"] == "active"

    links = {
        row["configuration_code"]
        for row in read_rows(ROOT / "data/master/source_configurations.csv")
        if row["source_code"] == SOURCE_CODE
    }
    assert links == set(CONFIGURATIONS)

    for path in (INJECTION_SPEC, MASS_SPEC):
        payload = json.loads(path.read_text(encoding="utf-8"))
        assert payload["source_page"] == 17
        assert payload["observation_date"] == "2026-02-02"
        assert {row["source_code"] for row in payload["rows"]} == {SOURCE_CODE}
        assert {row["configuration_code"] for row in payload["rows"]} == set(CONFIGURATIONS)


def test_injection_spec_has_ten_fuel_specific_rows_and_valid_enum_values() -> None:
    spec = load_spec(INJECTION_SPEC)
    plan = plan_import(ROOT, spec)
    assert spec.attribute_code == "injection_type"
    assert len(plan.expected_rows) == 10
    assert len(plan.missing_rows) == 10
    assert not plan.existing_rows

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
    assert actual == expected
    assert {row["id"] for row in plan.expected_rows} == {str(value) for value in range(8985, 8995)}
    assert all(row["source_code"] == SOURCE_CODE for row in plan.expected_rows)


def test_minimum_kerb_weight_spec_preserves_later_configurator_observations() -> None:
    spec = load_spec(MASS_SPEC)
    plan = plan_import(ROOT, spec)
    assert spec.attribute_code == "minimum_kerb_weight"
    assert len(plan.expected_rows) == 5
    assert len(plan.missing_rows) == 5
    assert not plan.existing_rows

    expected = {
        configuration: "1222" if configuration.endswith("_automatic") else "1194"
        for configuration in CONFIGURATIONS
    }
    actual = {
        row["configuration_code"]: row["value"]
        for row in plan.expected_rows
    }
    assert actual == expected
    assert {row["id"] for row in plan.expected_rows} == {str(value) for value in range(8995, 9000)}

    master = read_rows(ROOT / "data/master/configuration_attribute_values.csv")
    later = [
        row for row in master
        if row["configuration_code"] in CONFIGURATIONS
        and row["attribute_code"] == "minimum_kerb_weight"
        and row["observation_date"] == "2026-08-09"
    ]
    assert len(later) == 5
    assert {row["value"] for row in later} == {"1273", "1284", "1305", "1285", "1308"}
    assert all(row["source_code"].startswith("src_pl_cfgpdf_") for row in later)


def test_page17_imports_are_proposals_only_and_do_not_mutate_master() -> None:
    master = read_rows(ROOT / "data/master/configuration_attribute_values.csv")
    before = len(master)
    for path in (INJECTION_SPEC, MASS_SPEC):
        spec = load_spec(path)
        plan = plan_import(ROOT, spec)
        assert len(plan.missing_rows) == len(plan.expected_rows)
        assert not plan.existing_rows
    assert len(read_rows(ROOT / "data/master/configuration_attribute_values.csv")) == before
    assert max(int(row["id"]) for row in master) == 8984
