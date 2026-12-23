#!/usr/bin/env python3
"""Presence of buyer-facing key data for every configuration in the current offer.

Counts whether a value exists; it does not judge correctness or freshness.
Usage: python tools/portfolio_key_completeness.py [--csv gaps.csv]
"""

from __future__ import annotations

import argparse
import csv
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CORE = {
    "power": ("engine_power", "hybrid_system_power_total", "traction_motor_power",
              "electric_motor_power"),
    "torque": ("engine_torque", "electric_motor_torque"),
    "top_speed": ("top_speed",),
    "acceleration": ("acceleration_0_100",),
    "consumption": ("fuel_consumption_combined", "electric_energy_consumption"),
    "co2": ("co2_emissions",),
    "length": ("overall_length",),
    "width": ("overall_width",),
    "height": ("overall_height", "overall_height_source_stated", "roof_height_with_rails",
               "vehicle_height"),
    "wheelbase": ("wheelbase",),
    "boot": ("boot_capacity", "cargo_volume_vda", "cargo_volume_vda_to_luggage_cover",
             "cargo_volume_vda_to_seatback", "cargo_volume_without_spare_wheel_iso3832"),
    "kerb_weight": ("kerb_weight", "minimum_kerb_weight", "maximum_kerb_weight",
                    "minimum_mass_running_order_without_options"),
    "braked_trailer": ("braked_trailer_weight",),
    "seats": ("number_of_seats",),
    "gearbox": ("gearbox_type", "gearbox_source_description", "gear_count"),
}
NOT_APPLICABLE = {"spring": {"consumption", "co2"}}


def rows(path: str) -> list[dict[str, str]]:
    with (ROOT / path).open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, help="write the list of gaps to this file")
    args = parser.parse_args()

    excluded = {r["configuration_code"]
                for r in rows("data/reporting/current_offer_exclusions.csv")}
    model = {r["code"]: r["model_code"] for r in rows("data/master/versions.csv")}
    offer = {r["code"]: model[r["version_code"]]
             for r in rows("data/master/configurations.csv")
             if r["status"] == "active" and r["code"] not in excluded}
    have: dict[str, set[str]] = {code: set() for code in offer}
    for table in ("configuration_attribute_values", "configuration_attribute_value_ranges"):
        for row in rows(f"data/master/{table}.csv"):
            if row["configuration_code"] in have:
                have[row["configuration_code"]].add(row["attribute_code"])

    not_published = {(r["configuration_code"], r["key"])
                     for r in rows("data/reporting/key_data_not_published.csv")}

    total: Counter[str] = Counter()
    explained = 0
    filled: Counter[str] = Counter()
    gaps = []
    for code, family in sorted(offer.items()):
        for name, attributes in CORE.items():
            if name in NOT_APPLICABLE.get(family, set()):
                continue
            total[family] += 1
            if have[code].intersection(attributes):
                filled[family] += 1
            elif (code, name) in not_published:
                explained += 1
            else:
                gaps.append((family, code, name))

    for family in sorted(total):
        print(f"{family:22} {filled[family]:4}/{total[family]:<4} "
              f"{100 * filled[family] / total[family]:5.1f}%")
    all_total = sum(total.values())
    print(f"{'ALL':22} {sum(filled.values()):4}/{all_total:<4} "
          f"{100 * sum(filled.values()) / all_total:5.1f}%")
    print(f"configurations={len(offer)} excluded={len(excluded)} gaps={len(gaps)} "
          f"not_published={explained}")
    if args.csv:
        with args.csv.open("w", encoding="utf-8-sig", newline="") as handle:
            writer = csv.writer(handle, delimiter=";")
            writer.writerow(("model", "configuration", "missing"))
            writer.writerows(gaps)


if __name__ == "__main__":
    main()
