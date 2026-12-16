#!/usr/bin/env python3
"""Read-only exact comparison of retained Striker MY26 cennik facts to master."""
from __future__ import annotations
import argparse, csv, hashlib, json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
SOURCE = "src_pl_striker_price_my26_20261102"
DATE = "2026-11-02"

def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))

def fingerprint(path: Path) -> dict[str, str]:
    data = path.read_bytes()
    return {"path": str(path.relative_to(ROOT)),
            "sha256": hashlib.sha256(data).hexdigest(),
            "git_blob_sha": hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()}

def compare(category: str, expected: list[dict[str, Any]], master: list[dict[str, str]],
            keys: tuple[str, ...], values: tuple[str, ...]) -> dict[str, Any]:
    counts: dict[str, int] = {}
    rows = []
    norm = lambda value: "" if value is None else str(value).strip()
    for fact in expected:
        candidates = [row for row in master if all(norm(row.get(k)) == norm(fact.get(k)) for k in keys)]
        exact = [row for row in candidates if all(norm(row.get(k)) == norm(fact.get(k)) for k in values)]
        status = ("already_correct" if len(candidates) == len(exact) == 1 else
                  "missing_importable" if not candidates else
                  "needs_review" if len(candidates) > 1 else "requires_update")
        counts[status] = counts.get(status, 0) + 1
        rows.append({"status": status, "key": {k: fact.get(k, "") for k in keys},
                     "expected": {k: fact.get(k, "") for k in values},
                     "candidate_count": len(candidates), "exact_match_count": len(exact)})
    return {"category": category, "expected_rows": len(expected),
            "disposition_counts": counts,
            "all_exactly_matched": bool(expected) and counts == {"already_correct": len(expected)},
            "dispositions": rows}

def reconcile(root: Path = ROOT) -> dict[str, Any]:
    paths = {
        "equipment_import": root / "data/imports/striker_my26_equipment_page3_5_20261102.csv",
        "commercial_import": root / "data/imports/striker_commercial_item_configurations_20261102.csv",
        "availability_master": root / "data/master/configuration_attribute_availability.csv",
        "commercial_master": root / "data/master/commercial_item_configurations.csv",
        "scalar_master": root / "data/master/configuration_attribute_values.csv",
        "range_master": root / "data/master/configuration_attribute_value_ranges.csv",
    }
    missing = [str(p.relative_to(root)) for p in paths.values() if not p.is_file()]
    if missing:
        return {"status": "blocked_missing_inputs", "missing_inputs": missing}

    equipment = [{"configuration_code": r["configuration_code"], "attribute_code": r["attribute_code"],
                  "source_code": SOURCE, "observation_date": DATE,
                  "availability_status": r["availability_status"]} for r in read_csv(paths["equipment_import"])]
    commercial = [{"configuration_code": r["configuration_code"], "commercial_item_code": r["commercial_item_code"],
                   "source_code": SOURCE, "price_date": DATE, "availability_status": r["availability_status"],
                   "amount": r["amount"], "currency_code": r["currency_code"]} for r in read_csv(paths["commercial_import"])]

    scalar_facts, range_facts, spec_paths = [], [], []
    for directory, target, is_range in (
        ("data/imports/configuration_values", scalar_facts, False),
        ("data/imports/configuration_value_ranges", range_facts, True),
    ):
        for path in sorted((root / directory).glob("striker_my26_technical_*.json")):
            spec_paths.append(path)
            spec = json.loads(path.read_text(encoding="utf-8"))
            for row in spec.get("rows", []):
                fact = {"configuration_code": row["configuration_code"], "attribute_code": spec["attribute_code"],
                        "fuel_type_code": row.get("fuel_type_code", spec.get("fuel_type_code", "")),
                        "source_code": row["source_code"], "observation_date": spec["observation_date"]}
                if is_range:
                    fact.update({"minimum_value": row["minimum_value"], "maximum_value": row["maximum_value"],
                                 "lower_inclusive": str(row["lower_inclusive"]).lower(),
                                 "upper_inclusive": str(row["upper_inclusive"]).lower()})
                else:
                    fact.update({"gear_number": row.get("gear_number", ""), "value": row["value"]})
                target.append(fact)

    categories = [
        compare("equipment_availability", equipment, read_csv(paths["availability_master"]),
                ("configuration_code", "attribute_code", "source_code", "observation_date"), ("availability_status",)),
        compare("priced_options_and_packages", commercial, read_csv(paths["commercial_master"]),
                ("configuration_code", "commercial_item_code", "source_code", "price_date"),
                ("availability_status", "amount", "currency_code")),
        compare("technical_scalars", scalar_facts, read_csv(paths["scalar_master"]),
                ("configuration_code", "attribute_code", "fuel_type_code", "gear_number", "source_code", "observation_date"),
                ("value",)),
        compare("technical_ranges", range_facts, read_csv(paths["range_master"]),
                ("configuration_code", "attribute_code", "fuel_type_code", "source_code", "observation_date"),
                ("minimum_value", "maximum_value", "lower_inclusive", "upper_inclusive")),
    ]
    expected = {"equipment_availability": 682, "priced_options_and_packages": 121,
                "technical_scalars": 423, "technical_ranges": 21}
    count_errors = [f"{c['category']}: expected {expected[c['category']]}, found {c['expected_rows']}"
                    for c in categories if c["expected_rows"] != expected[c["category"]]]
    all_exact = not count_errors and all(c["all_exactly_matched"] for c in categories)
    inputs = list(paths.values()) + spec_paths
    return {
        "schema_version": 1, "report_id": "striker_my26_current_cennik_row_level_reconciliation_20261217_001",
        "source_code": SOURCE, "source_date": DATE,
        "status": "pass" if all_exact else "review_required",
        "scope": "Retained exact Striker cennik facts only; no PDF extraction/rendering, imports or master writes.",
        "categories": categories, "expected_count_errors": count_errors,
        "totals": {"facts_compared": sum(c["expected_rows"] for c in categories),
                   "exact_matches": sum(c["disposition_counts"].get("already_correct", 0) for c in categories),
                   "master_mutations": 0, "pdf_operations": 0},
        "input_fingerprints": [fingerprint(p) for p in inputs],
        "semantic_deferrals": [
            {"page": 5, "item": "literal P marker", "status": "not_interpreted"},
            {"page": 6, "item": "Hybrid 155 CO2 95/96 applicability", "status": "deferred"},
            {"page": 7, "item": "dimension applicability requiring exact pairing", "status": "deferred"}],
    }

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    result = reconcile()
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        totals = result.get("totals", {})
        print(f"Striker current cennik row-level reconciliation: {result['status'].upper()} "
              f"({totals.get('exact_matches', 0)}/{totals.get('facts_compared', 0)} exact)")
    return 0 if result["status"] == "pass" else 1

if __name__ == "__main__":
    raise SystemExit(main())
