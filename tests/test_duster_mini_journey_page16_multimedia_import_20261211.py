from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC_PATH = ROOT / "data/imports/configuration_attribute_availability/duster_mini_journey_page16_multimedia_20261211.json"
MASTER_PATH = ROOT / "data/master/configuration_attribute_availability.csv"
SOURCES_PATH = ROOT / "data/master/sources.csv"
SOURCE_CONFIGS_PATH = ROOT / "data/master/source_configurations.csv"
EXPECTED_SOURCE = "src_pl_duster_mini_brochure_20251020"


def test_duster_mini_journey_page16_multimedia_import_matches_master_and_source() -> None:
    spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    with SOURCES_PATH.open(encoding="utf-8-sig", newline="") as handle:
        sources = {row["code"]: row for row in csv.DictReader(handle)}
    source = sources[EXPECTED_SOURCE]
    assert source["sha256"] == spec["source"]["sha256"]
    assert source["external_reference"] == spec["source"]["url"]
    assert source["document_date"] == "2025-10-20"

    with MASTER_PATH.open(encoding="utf-8-sig", newline="") as handle:
        master = {row["code"]: row for row in csv.DictReader(handle)}
    records = spec["records"]
    assert len(records) == 7
    assert [row["id"] for row in records] == list(range(11092, 11099))
    assert len({row["code"] for row in records}) == 7
    assert len({(row["configuration_code"], row["attribute_code"]) for row in records}) == 7
    for row in records:
        assert row["code"] in master
        assert all(master[row["code"]][key] == str(row[key]) for key in (
            "id", "configuration_code", "attribute_code", "availability_status",
            "observation_date", "source_code",
        ))

    with SOURCE_CONFIGS_PATH.open(encoding="utf-8-sig", newline="") as handle:
        source_configs = {
            (row["source_code"], row["configuration_code"])
            for row in csv.DictReader(handle)
        }
    assert all(
        (EXPECTED_SOURCE, row["configuration_code"]) in source_configs
        for row in records
    )
    counts = {}
    for row in records:
        key = (row["attribute_code"], row["availability_status"])
        counts[key] = counts.get(key, 0) + 1
    assert counts == {
        ("touchscreen", "standard"): 1,
        ("wireless_smartphone_replication", "standard"): 2,
        ("driver_seat_lumbar_adjustment", "standard"): 1,
        ("side_mirrors_folding", "standard"): 1,
        ("youclip_phone_holder", "standard"): 1,
        ("adaptive_cruise_control", "not_available"): 1,
    }


def load_tests(loader, tests, pattern):
    """Run the plain-function contract under unittest without changing the test count."""
    test_duster_mini_journey_page16_multimedia_import_matches_master_and_source()
    return tests
