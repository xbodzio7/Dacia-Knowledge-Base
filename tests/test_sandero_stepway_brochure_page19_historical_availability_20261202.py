from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC_PATH = ROOT / "data/imports/configuration_attribute_availability/sandero_stepway_brochure_page19_historical_20260202.json"
MASTER_PATH = ROOT / "data/master/configuration_attribute_availability.csv"
SOURCES_PATH = ROOT / "data/master/sources.csv"
SOURCE_CONFIGS_PATH = ROOT / "data/master/source_configurations.csv"
SOURCE_CODE = "src_pl_sandero_stepway_brochure_20260202"
EXPECTED_CONFIGS = {
    "sandero_stepway_iii_essential_ecog120_manual",
    "sandero_stepway_iii_expression_ecog120_manual",
    "sandero_stepway_iii_expression_ecog120_automatic",
    "sandero_stepway_iii_extreme_ecog120_manual",
    "sandero_stepway_iii_extreme_ecog120_automatic",
}


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def test_page19_historical_availability_spec_is_source_bounded_and_not_applied() -> None:
    spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    source = next(row for row in read_rows(SOURCES_PATH) if row["code"] == SOURCE_CODE)
    assert source["sha256"] == spec["source"]["sha256"]
    assert source["external_reference"] == spec["source"]["url"]
    assert source["file_path"] == spec["source"]["file_path"]
    assert source["document_date"] == "2026-02-02"
    assert source["status"] == "active"

    links = {
        row["configuration_code"]
        for row in read_rows(SOURCE_CONFIGS_PATH)
        if row["source_code"] == SOURCE_CODE
    }
    assert links == EXPECTED_CONFIGS
    assert set(spec["scope"]["configurations"]) == EXPECTED_CONFIGS

    records = spec["records"]
    assert len(records) == 15
    assert [row["id"] for row in records] == list(range(10400, 10415))
    assert {row["configuration_code"] for row in records} == EXPECTED_CONFIGS
    assert {row["attribute_code"] for row in records} == {
        "heated_front_seats",
        "media_display_system",
        "rear_usb_c_ports",
    }
    assert all(row["source_code"] == SOURCE_CODE for row in records)
    assert all(row["observation_date"] == "2026-02-02" for row in records)
    assert len({
        (row["configuration_code"], row["attribute_code"], row["observation_date"], row["source_code"])
        for row in records
    }) == 15

    expected = {
        "heated_front_seats": {
            "sandero_stepway_iii_essential_ecog120_manual": "standard",
            "sandero_stepway_iii_expression_ecog120_manual": "optional",
            "sandero_stepway_iii_expression_ecog120_automatic": "optional",
            "sandero_stepway_iii_extreme_ecog120_manual": "optional",
            "sandero_stepway_iii_extreme_ecog120_automatic": "optional",
        },
        "media_display_system": {
            "sandero_stepway_iii_essential_ecog120_manual": "optional",
            "sandero_stepway_iii_expression_ecog120_manual": "standard",
            "sandero_stepway_iii_expression_ecog120_automatic": "standard",
            "sandero_stepway_iii_extreme_ecog120_manual": "standard",
            "sandero_stepway_iii_extreme_ecog120_automatic": "standard",
        },
        "rear_usb_c_ports": {
            "sandero_stepway_iii_essential_ecog120_manual": "optional",
            "sandero_stepway_iii_expression_ecog120_manual": "standard",
            "sandero_stepway_iii_expression_ecog120_automatic": "standard",
            "sandero_stepway_iii_extreme_ecog120_manual": "standard",
            "sandero_stepway_iii_extreme_ecog120_automatic": "standard",
        },
    }
    actual = {
        attribute: {
            row["configuration_code"]: row["availability_status"]
            for row in records if row["attribute_code"] == attribute
        }
        for attribute in expected
    }
    assert actual == expected

    master = read_rows(MASTER_PATH)
    assert max(int(row["id"]) for row in master) == 10399
    existing_keys = {
        (row["configuration_code"], row["attribute_code"], row["observation_date"], row["source_code"])
        for row in master
    }
    assert not any(
        (row["configuration_code"], row["attribute_code"], row["observation_date"], row["source_code"])
        in existing_keys
        for row in records
    )
    assert not any(row["code"] in {item["code"] for item in master} for row in records)
    assert spec["historical_policy"]["application_status"] == "prepared_not_applied"
    assert spec["historical_policy"]["preserve_later_observations"] is True
    assert len(spec["explicit_non_imports"]) == 2
