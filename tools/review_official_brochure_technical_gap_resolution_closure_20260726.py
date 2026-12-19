#!/usr/bin/env python3
"""Verify closure of the official brochure technical gap priority queue."""

from __future__ import annotations

import argparse
import csv
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path
from typing import Any, Mapping, Sequence

ROOT = Path(__file__).resolve().parents[1]
MASTER = ROOT / "data" / "master"
REPORTING = ROOT / "data" / "reporting"
REPORT = REPORTING / "official_brochure_technical_gap_resolution_closure_review.json"
ORIGINAL = REPORTING / "official_brochure_technical_gap_review.json"

SOURCES = {
    "src_pl_sandero_brochure_20260202",
    "src_pl_sandero_stepway_brochure_20260202",
    "src_pl_jogger_brochure_20251217",
    "src_pl_bigster_brochure_20251210",
    "src_pl_duster_mini_brochure_20251020",
}
LATER_JOGGER_CONFIGURATIONS = {
    "jogger_expression_5seat_ecog120_automatic",
    "jogger_expression_7seat_ecog120_automatic",
}

EXPECTED_SCALAR_BY_SOURCE = Counter(
    {
        "src_pl_sandero_brochure_20260202": 92,
        "src_pl_sandero_stepway_brochure_20260202": 72,
        "src_pl_jogger_brochure_20251217": 248,
        "src_pl_bigster_brochure_20251210": 180,
        "src_pl_duster_mini_brochure_20251020": 156,
    }
)
EXPECTED_RANGE_BY_SOURCE = Counter(
    {
        "src_pl_jogger_brochure_20251217": 58,
        "src_pl_duster_mini_brochure_20251020": 10,
    }
)
EXPECTED_CURRENT_RANGE_BY_SOURCE = EXPECTED_RANGE_BY_SOURCE + Counter(
    {"src_pl_bigster_brochure_20251210": 30, "src_pl_sandero_brochure_20260202": 20, "src_pl_sandero_stepway_brochure_20260202": 10}
)
EXPECTED_RESIDUAL_STATUS_COUNTS = Counter(
    {
        "covered_or_superseded": 5,
        "covered_or_explicitly_deferred": 4,
        "unmodeled_exact_configuration": 3,
        "no_observation": 2,
        "ambiguous_source_evidence": 1,
        "no_observation_or_generic_projection": 1,
    }
)
EXPECTED_RESOLVED = {
    "sandero_ecog120_automatic_exact_candidate",
    "bigster_gross_train_weight_candidate",
    "bigster_unbraked_trailer_weight_candidate",
    "duster_gross_train_weight_candidate",
    "duster_unbraked_trailer_weight_candidate",
    "jogger_hybrid155_acceleration_candidate",
    "jogger_hybrid_battery_capacity_candidate",
    "jogger_engine_speed_range_candidate",
    "bigster_chassis_measurement_modeling",
    "jogger_chassis_candidate_and_modeling",
    "sandero_chassis_and_maximum_mass_modeling",
    "stepway_chassis_and_maximum_mass_modeling",
    "duster_chassis_mass_and_payload_modeling",
}
EXPECTED_RESIDUAL = {
    "bigster_core_powertrain_covered_or_newer",
    "bigster_dimensions_covered_and_cargo_deferred",
    "jogger_core_powertrain_covered_or_newer",
    "jogger_mass_table_label_conflict",
    "jogger_blank_wltp_cells",
    "jogger_dimensions_and_cargo",
    "sandero_manual_core_covered",
    "sandero_tce100_without_exact_configuration",
    "sandero_wltp_placeholders",
    "sandero_dimensions_and_cargo",
    "stepway_core_covered",
    "stepway_tce110_without_exact_configuration",
    "stepway_dimensions_and_cargo",
    "duster_core_powertrain_covered_or_newer",
    "duster_hybridg150_without_exact_configuration",
    "duster_wltp_placeholders_and_dimensions",
}
CHECKERS = (
    ROOT / "tools" / "review_official_brochure_technical_gaps_20260726.py",
    ROOT / "tools" / "import_sandero_ecog120_automatic_brochure_technical_20260726.py",
    ROOT / "tools" / "import_bigster_duster_brochure_towing_masses_20260726.py",
    ROOT / "tools" / "import_jogger_brochure_hybrid_performance_20260726.py",
    ROOT / "tools" / "review_brochure_chassis_modeling_closure_20260726.py",
)


class ClosureError(RuntimeError):
    """Raised when the brochure gap closure contract drifts."""


def ensure(condition: bool, message: str) -> None:
    if not condition:
        raise ClosureError(message)


def rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        ensure(reader.fieldnames is not None, f"missing CSV header: {path}")
        return list(reader)


def load_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    ensure(isinstance(payload, dict), f"expected JSON object: {path}")
    return payload


def verify_report(payload: Mapping[str, Any]) -> None:
    ensure(payload.get("version") == 1, "unsupported closure review version")
    ensure(payload.get("kind") == "official_brochure_technical_gap_resolution_closure_review", "unexpected closure review kind")
    ensure(payload.get("reviewed_on") == "2026-07-26", "unexpected review date")
    ensure(payload.get("status") == "complete", "closure review is not complete")
    ensure(payload.get("source_review") == "official_brochure_technical_gap_review.json", "source review differs")

    inventory = payload.get("original_inventory")
    ensure(
        inventory
        == {
            "sources": 5,
            "classifications": 29,
            "priority_packages": 4,
            "priority_classifications": 13,
            "residual_classifications": 16,
        },
        "original inventory differs",
    )

    priorities = payload.get("priority_resolutions")
    ensure(isinstance(priorities, list) and len(priorities) == 4, "expected four priority resolutions")
    ensure([item.get("priority") for item in priorities] == [1, 2, 3, 4], "priority order differs")
    codes = {
        str(code)
        for item in priorities
        for code in item.get("classification_codes", [])
    }
    ensure(codes == EXPECTED_RESOLVED, "resolved classification set differs")
    ensure(sum(int(item.get("scalar_values", 0)) for item in priorities) == 379, "priority scalar total differs")
    ensure(sum(int(item.get("range_values", 0)) for item in priorities) == 68, "priority range total differs")
    ensure(sum(int(item.get("new_attributes", 0)) for item in priorities) == 4, "priority attribute total differs")

    ensure(
        payload.get("resolution_totals")
        == {"classifications": 13, "scalar_values": 379, "range_values": 68, "new_attributes": 4},
        "resolution totals differ",
    )

    coverage = payload.get("current_brochure_coverage")
    ensure(isinstance(coverage, dict), "current brochure coverage is missing")
    ensure(coverage.get("scalar_values") == 760, "coverage scalar total differs")
    ensure(coverage.get("range_values") == 68, "coverage range total differs")
    ensure(Counter(coverage.get("scalar_values_by_source", {})) == EXPECTED_SCALAR_BY_SOURCE, "reported source scalar totals differ")
    ensure(Counter(coverage.get("range_values_by_source", {})) == EXPECTED_RANGE_BY_SOURCE, "reported source range totals differ")
    ensure(coverage.get("priority_scalar_id_range") == [2189, 2567], "priority scalar ID range differs")
    ensure(coverage.get("priority_range_id_range") == [177, 244], "priority range ID range differs")

    residual = payload.get("residual_evidence")
    ensure(isinstance(residual, dict), "residual evidence is missing")
    ensure(residual.get("classifications") == 16, "residual classification total differs")
    ensure(Counter(residual.get("status_counts", {})) == EXPECTED_RESIDUAL_STATUS_COUNTS, "reported residual status counts differ")
    ensure(set(residual.get("classification_codes", [])) == EXPECTED_RESIDUAL, "reported residual classification set differs")

    rules = payload.get("non_inference_contract")
    ensure(isinstance(rules, list) and len(rules) == 5, "expected five non-inference rules")
    ensure(all(str(item).strip() for item in rules), "empty non-inference rule")
    next_package = payload.get("next_package")
    ensure(isinstance(next_package, dict), "next package is missing")
    ensure(next_package.get("name") == "Official Brochure Residual Evidence Review", "next package differs")


def verify_original_review() -> None:
    original = load_json(ORIGINAL)
    classifications = {
        str(item.get("code", "")): item
        for item in original.get("classifications", [])
        if isinstance(item, dict)
    }
    ensure(len(classifications) == 29, "original classification inventory differs")
    ensure(set(classifications) == EXPECTED_RESOLVED | EXPECTED_RESIDUAL, "original classification partition differs")
    ensure(
        Counter(classifications[code].get("status", "") for code in EXPECTED_RESIDUAL)
        == EXPECTED_RESIDUAL_STATUS_COUNTS,
        "residual source statuses differ",
    )

    queue = original.get("priority_queue")
    ensure(isinstance(queue, list) and len(queue) == 4, "original priority queue differs")
    queue_codes = {
        str(code)
        for item in queue
        for code in item.get("classification_codes", [])
    }
    ensure(queue_codes == EXPECTED_RESOLVED, "original priority queue classification set differs")


def verify_current_coverage() -> None:
    scalar = [
        row
        for row in rows(MASTER / "configuration_attribute_values.csv")
        if row.get("source_code") in SOURCES
        and not 8970 <= int(row.get("id", "0")) <= 8984  # Added after the 2026-07-26 review cutoff.
        and not 9054 <= int(row.get("id", "0")) <= 9065  # Sandero brochure observations added after the 2026-07-26 review cutoff.
        and not 9066 <= int(row.get("id", "0")) <= 9074  # Duster Mini speaker-count observations added after the 2026-07-26 review cutoff.
        and row.get("configuration_code") not in LATER_JOGGER_CONFIGURATIONS
        and not 9075 <= int(row.get("id", "0")) <= 9118  # Later Jogger steering-type and USB-port observations are outside the 2026-07-26 review cutoff.
    ]
    ranges = [
        row
        for row in rows(MASTER / "configuration_attribute_value_ranges.csv")
        if row.get("source_code") in SOURCES
    ]
    follow_up = (REPORTING / "brochure_generic_dimensions_semantic_mapping_review.json")
    imported = False
    if follow_up.is_file():
        imported = load_json(follow_up).get("import_receipt", {}).get("status") == "imported"
    expected_scalar = Counter(EXPECTED_SCALAR_BY_SOURCE)
    expected_total = 760
    stepway_brochure_import = [row for row in scalar if row.get("source_code") == "src_pl_sandero_stepway_brochure_20260202" and 9000 <= int(row.get("id", "0")) <= 9014]
    if stepway_brochure_import:
        ensure(len(stepway_brochure_import) == 15, "Stepway brochure scalar import receipt differs")
        ensure([int(row["id"]) for row in sorted(stepway_brochure_import, key=lambda row: int(row["id"]))] == list(range(9000, 9015)), "Stepway brochure scalar import IDs differ")
        ensure(Counter(row.get("attribute_code", "") for row in stepway_brochure_import) == Counter({"youclip_mount_points": 5, "usb_ports_count": 5, "speaker_count": 5}), "Stepway brochure scalar import attribute distribution differs")
        ensure({row.get("observation_date", "") for row in stepway_brochure_import} == {"2026-02-02"}, "Stepway brochure scalar import observation date differs")
        expected_scalar.update({"src_pl_sandero_stepway_brochure_20260202": 15})
        expected_total += 15
    if imported:
        expected_scalar.update(
            {
                "src_pl_sandero_brochure_20260202": 40,
                "src_pl_jogger_brochure_20251217": 242,
                "src_pl_duster_mini_brochure_20251020": 100,
            }
        )
        # Preserve the separately counted Stepway brochure rows when the generic-dimensions receipt resets the baseline.
        # The baseline also includes the 12 Duster Mini multimedia observations added in this package.
        expected_total = 1130 + len(stepway_brochure_import)
    third_row_folding_receipt = [
        row for row in scalar
        if row.get("source_code") == "src_pl_jogger_brochure_20251217"
        and 9119 <= int(row.get("id", "0")) <= 9129
    ]
    if third_row_folding_receipt:
        ensure(len(third_row_folding_receipt) == 11, "Jogger third-row folding receipt count differs")
        ensure(
            [int(row["id"]) for row in sorted(third_row_folding_receipt, key=lambda row: int(row["id"]))]
            == list(range(9119, 9130)),
            "Jogger third-row folding receipt IDs differ",
        )
        ensure(
            {row.get("attribute_code", "") for row in third_row_folding_receipt}
            == {"third_row_folding"},
            "Jogger third-row folding receipt attribute differs",
        )
        ensure(
            {row.get("value", "") for row in third_row_folding_receipt}
            == {"2 niezależnie składane i wyjmowane siedzenia"},
            "Jogger third-row folding receipt value differs",
        )
        ensure(
            {row.get("observation_date", "") for row in third_row_folding_receipt}
            == {"2025-12-17"},
            "Jogger third-row folding receipt date differs",
        )
        expected_scalar.update({"src_pl_jogger_brochure_20251217": 11})
        expected_total += 11
    stepway_page17_import = [
        row for row in scalar
        if row.get("source_code") == "src_pl_sandero_stepway_brochure_20260202"
        and 9015 <= int(row.get("id", "0")) <= 9029
    ]
    if stepway_page17_import:
        ensure(len(stepway_page17_import) == 15, "Stepway page-17 scalar import receipt differs")
        ensure(
            [int(row["id"]) for row in sorted(stepway_page17_import, key=lambda row: int(row["id"]))]
            == list(range(9015, 9030)),
            "Stepway page-17 scalar import IDs differ",
        )
        ensure(
            Counter(row.get("attribute_code", "") for row in stepway_page17_import)
            == Counter({"injection_type": 10, "minimum_kerb_weight": 5}),
            "Stepway page-17 scalar import attribute distribution differs",
        )
        ensure(
            {row.get("observation_date", "") for row in stepway_page17_import} == {"2026-02-02"},
            "Stepway page-17 scalar import observation date differs",
        )
        expected_scalar.update({"src_pl_sandero_stepway_brochure_20260202": 15})
        expected_total += 15
    stepway_page20_import = [
        row for row in scalar
        if row.get("source_code") == "src_pl_sandero_stepway_brochure_20260202"
        and 9030 <= int(row.get("id", "0")) <= 9034
    ]
    if stepway_page20_import:
        ensure(len(stepway_page20_import) == 5, "Stepway page-20 folded-mirror width receipt differs")
        ensure(
            [int(row["id"]) for row in sorted(stepway_page20_import, key=lambda row: int(row["id"]))]
            == list(range(9030, 9035)),
            "Stepway page-20 folded-mirror width IDs differ",
        )
        ensure(
            {row.get("attribute_code", "") for row in stepway_page20_import}
            == {"overall_width_with_mirrors_folded"},
            "Stepway page-20 folded-mirror width attribute differs",
        )
        ensure({row.get("value", "") for row in stepway_page20_import} == {"1853"}, "Stepway page-20 folded-mirror width values differ")
        ensure({row.get("observation_date", "") for row in stepway_page20_import} == {"2026-02-02"}, "Stepway page-20 observation date differs")
        expected_scalar.update({"src_pl_sandero_stepway_brochure_20260202": 5})
        expected_total += 5
    eco_mode = [
        row
        for row in scalar
        if row.get("source_code") == "src_pl_bigster_brochure_20251210"
        and row.get("attribute_code") == "eco_mode"
    ]
    if eco_mode:
        ensure(len(eco_mode) == 14, "Bigster eco-mode receipt differs")
        expected_scalar.update({"src_pl_bigster_brochure_20251210": 14})
        expected_total += 14
    deferred_gap_attributes = {
        "hybrid_system_power_total": 3,
        "traction_motor_torque": 3,
        "hybrid_battery_type": 14,
    }
    deferred_gap = [
        row
        for row in scalar
        if row.get("source_code") == "src_pl_bigster_brochure_20251210"
        and row.get("attribute_code") in deferred_gap_attributes
    ]
    if deferred_gap:
        ensure(
            Counter(row.get("attribute_code", "") for row in deferred_gap)
            == Counter(deferred_gap_attributes),
            "Bigster deferred import-gap receipt differs",
        )
        expected_scalar.update({"src_pl_bigster_brochure_20251210": 20})
        expected_total += 20
    rpm_conflicts = [
        row
        for row in scalar
        if row.get("source_code") == "src_pl_bigster_brochure_20251210"
        and row.get("attribute_code") in {"max_power_rpm", "max_torque_rpm"}
        and row.get("configuration_code", "").endswith("hybridg150_4x4_automatic")
    ]
    if rpm_conflicts:
        ensure(
            Counter((row.get("attribute_code", ""), row.get("value", "")) for row in rpm_conflicts)
            == Counter({("max_power_rpm", "4500"): 3, ("max_torque_rpm", "4000"): 3}),
            "Bigster RPM conflict-observation receipt differs",
        )
        expected_scalar.update({"src_pl_bigster_brochure_20251210": 6})
        expected_total += 6
    emission_conflicts = [
        row
        for row in scalar
        if row.get("source_code") == "src_pl_bigster_brochure_20251210"
        and row.get("attribute_code") == "emission_standard"
    ]
    if emission_conflicts:
        ensure(len(emission_conflicts) == 14, "Bigster emission-standard conflict-observation receipt differs")
        ensure({row.get("value", "") for row in emission_conflicts} == {"euro_6e_bis"}, "Bigster emission-standard values differ")
        expected_scalar.update({"src_pl_bigster_brochure_20251210": 14})
        expected_total += 14
    voltage_conflicts = [
        row
        for row in scalar
        if row.get("source_code") == "src_pl_bigster_brochure_20251210"
        and row.get("attribute_code") == "hybrid_system_voltage"
        and row.get("value") == "280"
    ]
    if voltage_conflicts:
        ensure(len(voltage_conflicts) == 3, "Bigster Hybrid 155 voltage conflict-observation receipt differs")
        ensure({row.get("configuration_code", "") for row in voltage_conflicts} == {
            "bigster_expression_hybrid155_4x2_automatic",
            "bigster_extreme_hybrid155_4x2_automatic",
            "bigster_journey_hybrid155_4x2_automatic",
        }, "Bigster Hybrid 155 voltage targets differ")
        expected_scalar.update({"src_pl_bigster_brochure_20251210": 3})
        expected_total += 3
    battery_capacity_conflicts = [
        row
        for row in scalar
        if row.get("source_code") == "src_pl_bigster_brochure_20251210"
        and row.get("attribute_code") == "hybrid_battery_capacity_source_stated"
        and row.get("value") == "0.84"
    ]
    if battery_capacity_conflicts:
        ensure(
            len(battery_capacity_conflicts) == 11,
            "Bigster battery-capacity conflict-observation receipt differs",
        )
        ensure(
            {row.get("configuration_code", "") for row in battery_capacity_conflicts}
            == {
                "bigster_essential_mildhybrid140_4x2_manual",
                "bigster_expression_mildhybrid140_4x2_manual",
                "bigster_extreme_mildhybrid140_4x2_manual",
                "bigster_journey_mildhybrid140_4x2_manual",
                "bigster_essential_mildhybridg140_4x2_manual",
                "bigster_expression_mildhybridg140_4x2_manual",
                "bigster_extreme_mildhybridg140_4x2_manual",
                "bigster_journey_mildhybridg140_4x2_manual",
                "bigster_expression_hybridg150_4x4_automatic",
                "bigster_extreme_hybridg150_4x4_automatic",
                "bigster_journey_hybridg150_4x4_automatic",
            },
            "Bigster battery-capacity conflict targets differ",
        )
        expected_scalar.update({"src_pl_bigster_brochure_20251210": 11})
        expected_total += 11
    bigster_page23_dimensions = [
        row for row in scalar
        if row.get("source_code") == "src_pl_bigster_brochure_20251210"
        and 8290 <= int(row.get("id", "0")) <= 8415
    ]
    if bigster_page23_dimensions:
        ensure(len(bigster_page23_dimensions) == 126, "Bigster page-23 dimension receipt differs")
        ensure(
            [int(row["id"]) for row in sorted(bigster_page23_dimensions, key=lambda row: int(row["id"]))]
            == list(range(8290, 8416)),
            "Bigster page-23 dimension IDs differ",
        )
        ensure(
            Counter(row.get("attribute_code", "") for row in bigster_page23_dimensions)
            == Counter({
                "overall_width": 14,
                "overall_width_with_mirrors": 14,
                "front_track": 14,
                "rear_track": 14,
                "wheelbase": 14,
                "front_overhang": 14,
                "rear_overhang": 14,
                "ground_clearance": 14,
                "overall_height": 14,
            }),
            "Bigster page-23 dimension attribute distribution differs",
        )
        expected_scalar.update({"src_pl_bigster_brochure_20251210": 126})
        expected_total += 126

    bigster_overall_length = [
        row for row in scalar
        if row.get("source_code") == "src_pl_bigster_brochure_20251210"
        and row.get("attribute_code") == "overall_length"
        and row.get("observation_date") == "2025-12-10"
    ]
    if bigster_overall_length:
        ensure(len(bigster_overall_length) == 14, "Bigster historical overall-length receipt differs")
        ensure(
            [int(row["id"]) for row in bigster_overall_length] == list(range(8203, 8217)),
            "Bigster historical overall-length IDs differ",
        )
        ensure({row.get("value", "") for row in bigster_overall_length} == {"4570"}, "Bigster historical overall-length values differ")
        ensure(len({row.get("configuration_code", "") for row in bigster_overall_length}) == 14, "Bigster historical overall-length targets differ")
        expected_scalar.update({"src_pl_bigster_brochure_20251210": 14})
        expected_total += 14
    jogger_acceleration = [
        row
        for row in scalar
        if row.get("source_code") == "src_pl_jogger_brochure_20251217"
        and row.get("attribute_code") == "acceleration_0_100"
        and 3336 <= int(row.get("id", "0")) <= 3361
    ]
    if jogger_acceleration:
        ensure(len(jogger_acceleration) == 26, "Jogger acceleration source-observation receipt differs")
        ensure(
            [int(row["id"]) for row in jogger_acceleration] == list(range(3336, 3362)),
            "Jogger acceleration source-observation IDs differ",
        )
        expected_scalar.update({"src_pl_jogger_brochure_20251217": 26})
        expected_total += 26
    jogger_minimum_kerb_weight = [
        row
        for row in scalar
        if row.get("source_code") == "src_pl_jogger_brochure_20251217"
        and row.get("attribute_code") == "minimum_kerb_weight"
        and 3362 <= int(row.get("id", "0")) <= 3383
    ]
    if jogger_minimum_kerb_weight:
        ensure(len(jogger_minimum_kerb_weight) == 22, "Jogger minimum-kerb-weight source-observation receipt differs")
        ensure(
            [int(row["id"]) for row in jogger_minimum_kerb_weight] == list(range(3362, 3384)),
            "Jogger minimum-kerb-weight source-observation IDs differ",
        )
        ensure(
            Counter(row.get("value", "") for row in jogger_minimum_kerb_weight)
            == Counter({"1193": 3, "1292": 3, "1326": 2, "1359": 3, "1221": 3, "1321": 3, "1354": 2, "1388": 3}),
            "Jogger minimum-kerb-weight source-observation values differ",
        )
        expected_scalar.update({"src_pl_jogger_brochure_20251217": 22})
        expected_total += 22
    jogger_fuel_lpg_capacities = [
        row
        for row in scalar
        if row.get("source_code") == "src_pl_jogger_brochure_20251217"
        and 3384 <= int(row.get("id", "0")) <= 3425
    ]
    if jogger_fuel_lpg_capacities:
        ensure(len(jogger_fuel_lpg_capacities) == 42, "Jogger fuel/LPG capacity source-observation receipt differs")
        ensure(
            [int(row["id"]) for row in jogger_fuel_lpg_capacities] == list(range(3384, 3426)),
            "Jogger fuel/LPG capacity source-observation IDs differ",
        )
        ensure(
            Counter((row.get("attribute_code", ""), row.get("fuel_type_code", ""), row.get("value", "")) for row in jogger_fuel_lpg_capacities)
            == Counter({
                ("fuel_tank_capacity", "petrol", "50"): 10,
                ("fuel_tank_capacity", "", "50"): 12,
                ("lpg_vessel_capacity_total", "lpg", "50"): 10,
                ("lpg_vessel_filling_capacity", "lpg", "40"): 10,
            }),
            "Jogger fuel/LPG capacity source-observation semantics differ",
        )
        expected_scalar.update({"src_pl_jogger_brochure_20251217": 42})
        expected_total += 42
    jogger_gross_vehicle_weight = [
        row
        for row in scalar
        if row.get("source_code") == "src_pl_jogger_brochure_20251217"
        and row.get("attribute_code") == "gross_vehicle_weight"
        and 3426 <= int(row.get("id", "0")) <= 3447
    ]
    if jogger_gross_vehicle_weight:
        ensure(len(jogger_gross_vehicle_weight) == 22, "Jogger gross-vehicle-weight source-observation receipt differs")
        ensure([int(row["id"]) for row in jogger_gross_vehicle_weight] == list(range(3426, 3448)), "Jogger gross-vehicle-weight source-observation IDs differ")
        ensure(
            Counter(row.get("value", "") for row in jogger_gross_vehicle_weight)
            == Counter({"1685": 3, "1765": 3, "1785": 2, "1830": 3, "1855": 3, "1940": 3, "1960": 2, "2000": 3}),
            "Jogger gross-vehicle-weight source-observation values differ",
        )
        expected_scalar.update({"src_pl_jogger_brochure_20251217": 22})
        expected_total += 22
    jogger_braked_trailer_weight = [
        row
        for row in scalar
        if row.get("source_code") == "src_pl_jogger_brochure_20251217"
        and row.get("attribute_code") == "braked_trailer_weight"
    ]
    if jogger_braked_trailer_weight:
        ensure(len(jogger_braked_trailer_weight) == 16, "Jogger non-Hybrid braked-trailer source-observation receipt differs")
        ensure(
            [int(row["id"]) for row in jogger_braked_trailer_weight] == list(range(3448, 3464)),
            "Jogger non-Hybrid braked-trailer source-observation IDs differ",
        )
        ensure(
            {row.get("configuration_code", "") for row in jogger_braked_trailer_weight}
            == {
                "jogger_expression_5seat_tce110_manual",
                "jogger_extreme_5seat_tce110_manual",
                "jogger_journey_5seat_tce110_manual",
                "jogger_essential_5seat_ecog120_manual",
                "jogger_expression_5seat_ecog120_manual",
                "jogger_extreme_5seat_ecog120_manual",
                "jogger_extreme_5seat_ecog120_automatic",
                "jogger_journey_5seat_ecog120_automatic",
                "jogger_expression_7seat_tce110_manual",
                "jogger_extreme_7seat_tce110_manual",
                "jogger_journey_7seat_tce110_manual",
                "jogger_essential_7seat_ecog120_manual",
                "jogger_expression_7seat_ecog120_manual",
                "jogger_extreme_7seat_ecog120_manual",
                "jogger_extreme_7seat_ecog120_automatic",
                "jogger_journey_7seat_ecog120_automatic",
            },
            "Jogger non-Hybrid braked-trailer targets differ",
        )
        ensure(
            {row.get("value", "") for row in jogger_braked_trailer_weight} == {"1200"},
            "Jogger non-Hybrid braked-trailer values differ",
        )
        expected_scalar.update({"src_pl_jogger_brochure_20251217": 16})
        expected_total += 16
    duster_page20_exact_scalar_gap = [
        row
        for row in scalar
        if row.get("source_code") == "src_pl_duster_mini_brochure_20251020"
        and 3464 <= int(row.get("id", "0")) <= 3498
    ]
    if duster_page20_exact_scalar_gap:
        ensure(len(duster_page20_exact_scalar_gap) == 35, "Duster page-20 exact scalar gap receipt differs")
        ensure([int(row["id"]) for row in duster_page20_exact_scalar_gap] == list(range(3464, 3499)), "Duster page-20 exact scalar gap IDs differ")
        ensure(
            Counter(row.get("attribute_code", "") for row in duster_page20_exact_scalar_gap)
            == Counter({
                "emission_standard": 7,
                "particulate_filter": 7,
                "start_stop_system": 7,
                "eco_mode": 7,
                "gross_vehicle_weight": 7,
            }),
            "Duster page-20 exact scalar gap attribute distribution differs",
        )
        ensure(
            {row.get("configuration_code", "") for row in duster_page20_exact_scalar_gap}
            == {
                "duster_iii_essential_ecog120_4x2_manual",
                "duster_iii_expression_ecog120_4x2_manual",
                "duster_iii_extreme_ecog120_4x2_manual",
                "duster_iii_journey_ecog120_4x2_manual",
                "duster_iii_expression_mildhybrid140_4x2_manual",
                "duster_iii_extreme_mildhybrid140_4x2_manual",
                "duster_iii_journey_mildhybrid140_4x2_manual",
            },
            "Duster page-20 exact scalar gap target set differs",
        )
        ensure(not any(row.get("attribute_code") == "injection_type" for row in duster_page20_exact_scalar_gap), "Duster unscoped injection entered the package")
        expected_scalar.update({"src_pl_duster_mini_brochure_20251020": 35})
        expected_total += 35

    grade_detail_rows = [
        row
        for row in scalar
        if row.get("source_code") == "src_pl_bigster_brochure_20251210"
        and row.get("observation_date") == "2025-12-10"
        and row.get("attribute_code") in {
            "parking_brake_type",
            "steering_wheel_material",
            "rear_seat_folding",
            "speaker_count",
        }
    ]
    if grade_detail_rows:
        ensure(len(grade_detail_rows) == 56, "Bigster grade-specific cabin-detail receipt differs")
        ensure(
            Counter(row.get("attribute_code", "") for row in grade_detail_rows)
            == Counter({
                "parking_brake_type": 14,
                "steering_wheel_material": 14,
                "rear_seat_folding": 14,
                "speaker_count": 14,
            }),
            "Bigster grade-specific cabin-detail attribute distribution differs",
        )
        ensure(
            [int(row["id"]) for row in sorted(grade_detail_rows, key=lambda row: int(row["id"]))]
            == list(range(8234, 8290)),
            "Bigster grade-specific cabin-detail IDs differ",
        )
        expected_scalar.update({"src_pl_bigster_brochure_20251210": 56})
        expected_total += 56

    youclip_rows = [
        row
        for row in scalar
        if row.get("source_code") == "src_pl_bigster_brochure_20251210"
        and row.get("attribute_code") == "youclip_mount_points"
    ]
    if youclip_rows:
        ensure(len(youclip_rows) == 14, "Bigster page-21 YouClip count differs")
        ensure(
            Counter(row.get("value", "") for row in youclip_rows)
            == Counter({"4": 2, "5": 12}),
            "Bigster page-21 YouClip grade counts differ",
        )
        expected_scalar.update({"src_pl_bigster_brochure_20251210": 14})
        expected_total += 14

    ensure(len(scalar) == expected_total, f"expected exactly {expected_total} brochure scalar values")



    payload_range_conflicts = [
        row
        for row in ranges
        if row.get("source_code") == "src_pl_bigster_brochure_20251210"
        and row.get("attribute_code") == "maximum_payload"
        and row.get("minimum_value") == "452"
        and row.get("maximum_value") == "521"
    ]
    expected_ranges = Counter(EXPECTED_CURRENT_RANGE_BY_SOURCE)
    expected_range_total = 128
    if payload_range_conflicts:
        ensure(
            len(payload_range_conflicts) == 4,
            "Bigster Mild Hybrid-G 140 payload conflict-observation receipt differs",
        )
        ensure(
            {row.get("configuration_code", "") for row in payload_range_conflicts}
            == {
                "bigster_essential_mildhybridg140_4x2_manual",
                "bigster_expression_mildhybridg140_4x2_manual",
                "bigster_extreme_mildhybridg140_4x2_manual",
                "bigster_journey_mildhybridg140_4x2_manual",
            },
            "Bigster Mild Hybrid-G 140 payload targets differ",
        )
        expected_ranges.update({"src_pl_bigster_brochure_20251210": 4})
        expected_range_total += 4
    ensure(
        len(ranges) == expected_range_total,
        f"expected exactly {expected_range_total} current brochure ranges",
    )
    ensure(Counter(row.get("source_code", "") for row in scalar) == expected_scalar, "master source scalar totals differ")
    ensure(Counter(row.get("source_code", "") for row in ranges) == expected_ranges, "current master source range totals differ")

    priority_scalar = [row for row in scalar if 2189 <= int(row["id"]) <= 2567]
    priority_ranges = [row for row in ranges if 177 <= int(row["id"]) <= 244]
    ensure(len(priority_scalar) == 379, "priority scalar receipt differs")
    ensure([int(row["id"]) for row in priority_scalar] == list(range(2189, 2568)), "priority scalar IDs are not contiguous")
    ensure(len(priority_ranges) == 68, "priority range receipt differs")
    ensure([int(row["id"]) for row in priority_ranges] == list(range(177, 245)), "priority range IDs are not contiguous")
    if imported:
        dimensions = [row for row in scalar if 2568 <= int(row["id"]) <= 2949]
        ensure(len(dimensions) == 382, "generic dimension follow-up receipt differs")
        ensure([int(row["id"]) for row in dimensions] == list(range(2568, 2950)), "generic dimension IDs differ")

def verify_non_import_boundaries() -> None:
    scalar = [
        row
        for row in rows(MASTER / "configuration_attribute_values.csv")
        if row.get("source_code") in SOURCES
    ]
    jogger_mass = {"maximum_kerb_weight", "gross_train_weight"}
    ensure(
        not any(
            row.get("source_code") == "src_pl_jogger_brochure_20251217"
            and row.get("attribute_code") in jogger_mass
            for row in scalar
        ),
        "ambiguous Jogger mass evidence was imported",
    )
    placeholder_attributes = {"co2_emissions", "fuel_consumption_combined"}
    ensure(
        not any(
            row.get("source_code") in {"src_pl_jogger_brochure_20251217", "src_pl_sandero_brochure_20260202"}
            and row.get("attribute_code") in placeholder_attributes
            for row in scalar
        ),
        "blank or placeholder WLTP evidence was imported",
    )
    approved_attributes = {
        "overall_length", "overall_width", "overall_width_with_mirrors", "overall_height",
        "roof_height_with_rails", "wheelbase", "ground_clearance", "front_track",
        "rear_track", "front_overhang", "rear_overhang",
    }
    dimensions = [
            row for row in scalar
            if row.get("attribute_code") in approved_attributes
            and not 8970 <= int(row.get("id", "0")) <= 8984  # Later page-20 import, outside the July review.
            and not 9054 <= int(row.get("id", "0")) <= 9065  # Later Sandero brochure import, outside the July review.
            and not 9066 <= int(row.get("id", "0")) <= 9074  # Later Duster Mini speaker-count import, outside the July review.
        ]
    if dimensions:
        approved = [row for row in dimensions if 2568 <= int(row["id"]) <= 2949]
        later_jogger_configs = {
            "jogger_expression_5seat_ecog120_automatic",
            "jogger_expression_7seat_ecog120_automatic",
        }
        later_jogger_dimension_receipt = [
            row for row in dimensions
            if row.get("configuration_code") in later_jogger_configs
        ]
        ensure(
            len(dimensions) == 544
            and len(approved) == 382
            and len(later_jogger_dimension_receipt) == 22,
            "generic dimension baseline or dated Jogger follow-up receipt differs",
        )
        ensure(
            [int(row["id"]) for row in sorted(later_jogger_dimension_receipt, key=lambda row: int(row["id"]))]
            == list(range(9163, 9174)) + list(range(9209, 9220)),
            "Jogger page-22 dimension follow-up IDs differ",
        )
        ensure(
            {row.get("source_code", "") for row in later_jogger_dimension_receipt}
            == {"src_pl_jogger_brochure_20251217"}
            and {row.get("observation_date", "") for row in later_jogger_dimension_receipt}
            == {"2025-12-17"}
            and {row.get("attribute_code", "") for row in later_jogger_dimension_receipt}
            == approved_attributes
            and all(
                "Source page 22" in row.get("notes", "")
                for row in later_jogger_dimension_receipt
            ),
            "Jogger page-22 dimension follow-up lacks exact source-page evidence",
        )
        front_rear_view_rows = [
            row for row in later_jogger_dimension_receipt
            if int(row["id"]) in set(range(9163, 9169)) | set(range(9209, 9215))
        ]
        side_view_rows = [
            row for row in later_jogger_dimension_receipt
            if int(row["id"]) in set(range(9169, 9174)) | set(range(9215, 9220))
        ]
        ensure(
            len(front_rear_view_rows) == 12
            and all("wersji 5- i 7-miejscowej" in row.get("notes", "") for row in front_rear_view_rows),
            "Jogger front/rear dimensions lack the explicit five-/seven-seat source label",
        )
        ensure(
            len(side_view_rows) == 10
            and all("WIDOK Z BOKU" in row.get("notes", "") for row in side_view_rows),
            "Jogger side-view dimensions lack the exact diagram-view label",
        )
        mapping_review = json.loads(
            (REPORTING / "brochure_generic_dimensions_semantic_mapping_review.json").read_text(encoding="utf-8")
        )
        jogger_mapping = next(
            item for item in mapping_review["sources"]
            if item.get("source_code") == "src_pl_jogger_brochure_20251217"
        )
        ensure(
            "both side diagrams repeat the same exterior dimensions" in jogger_mapping.get("projection_basis", ""),
            "Jogger side-view cross-seat mapping is not supported by the retained visual review",
        )
        ensure(
            Counter(row.get("source_code", "") for row in approved)
            == Counter(
                {
                    "src_pl_sandero_brochure_20260202": 40,
                    "src_pl_jogger_brochure_20251217": 242,
                    "src_pl_duster_mini_brochure_20251020": 100,
                }
            ),
            "approved generic dimension source totals differ",
        )
        ensure(not any(row.get("attribute_code") in {"approach_angle", "departure_angle"} for row in approved), "seatback angle was imported as an off-road angle")

def verify_receipts() -> None:
    for checker in CHECKERS:
        ensure(checker.is_file(), f"checker missing: {checker}")
        completed = subprocess.run(
            [sys.executable, str(checker), "--check"],
            cwd=ROOT,
            text=True,
            capture_output=True,
            check=False,
        )
        ensure(completed.returncode == 0, completed.stderr or completed.stdout or f"checker failed: {checker}")


def check() -> None:
    verify_report(load_json(REPORT))
    verify_original_review()
    verify_current_coverage()
    verify_non_import_boundaries()
    verify_receipts()


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="run the read-only verification (default)")
    parser.parse_args(argv)
    try:
        check()
    except (ClosureError, OSError, ValueError, KeyError, TypeError, json.JSONDecodeError) as error:
        parser.error(str(error))
    print("PASS: official brochure technical gap resolution closure review")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
