#!/usr/bin/env python3
"""Read-only exact comparison of retained Bigster MY26 current-cennik voltage facts to master."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
SPEC_PATH = "data/imports/configuration_values/bigster-page6-hybrid155-system-voltage-20261102.json"
MASTER_PATH = "data/master/configuration_attribute_values.csv"
SOURCE_REGISTRY_PATH = "data/master/sources.csv"
SOURCE = "src_pl_bigster_price_my26_20261102"
DATE = "2026-11-02"
SOURCE_SHA256 = "592f28852118b57fe6bdef75864ea479d9e01bb9af9a166108014eff4ae85b5b"
KEYS = ("configuration_code", "attribute_code", "fuel_type_code", "gear_number", "source_code", "observation_date")
VALUES = ("value",)


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def fingerprint(path: Path, root: Path = ROOT) -> dict[str, str]:
    data = path.read_bytes()
    return {
        "path": str(path.relative_to(root)),
        "sha256": hashlib.sha256(data).hexdigest(),
        "git_blob_sha": hashlib.sha1(b"blob " + str(len(data)).encode() + b"\\0" + data).hexdigest(),
    }


def reconcile(root: Path = ROOT) -> dict[str, Any]:
    paths = [root / SPEC_PATH, root / MASTER_PATH, root / SOURCE_REGISTRY_PATH]
    missing = [str(path.relative_to(root)) for path in paths if not path.is_file()]
    if missing:
        return {"status": "blocked_missing_inputs", "missing_inputs": missing}

    spec = json.loads(paths[0].read_text(encoding="utf-8"))
    source_rows = [row for row in read_csv(paths[2]) if row.get("code") == SOURCE]
    source_identity_valid = (
        len(source_rows) == 1
        and source_rows[0].get("sha256") == SOURCE_SHA256
        and source_rows[0].get("document_date") == DATE
    )
    expected = []
    for row in spec.get("rows", []):
        expected.append({
            "configuration_code": row["configuration_code"],
            "attribute_code": spec["attribute_code"],
            "fuel_type_code": spec.get("fuel_type_code", ""),
            "gear_number": "",
            "source_code": row["source_code"],
            "observation_date": spec["observation_date"],
            "value": row["value"],
        })

    master = read_csv(paths[1])
    counts: dict[str, int] = {}
    dispositions = []
    norm = lambda value: "" if value is None else str(value).strip()
    for fact in expected:
        candidates = [row for row in master if all(norm(row.get(key)) == norm(fact.get(key)) for key in KEYS)]
        exact = [row for row in candidates if all(norm(row.get(value)) == norm(fact.get(value)) for value in VALUES)]
        status = (
            "already_correct" if len(candidates) == len(exact) == 1
            else "missing_importable" if not candidates
            else "needs_review" if len(candidates) > 1
            else "requires_update"
        )
        counts[status] = counts.get(status, 0) + 1
        dispositions.append({
            "status": status,
            "key": {key: fact.get(key, "") for key in KEYS},
            "expected": {value: fact.get(value, "") for value in VALUES},
            "candidate_count": len(candidates),
            "exact_match_count": len(exact),
        })

    count_valid = (
        spec.get("kind") == "configuration_attribute_values"
        and spec.get("attribute_code") == "hybrid_system_voltage"
        and spec.get("observation_date") == DATE
        and len(expected) == 3
        and all(row["source_code"] == SOURCE and row["value"] == "280" for row in expected)
    )
    all_exact = count_valid and source_identity_valid and counts == {"already_correct": 3}
    return {
        "schema_version": 1,
        "report_id": "bigster_my26_current_cennik_voltage_row_reconciliation_20261217_001",
        "source_code": SOURCE,
        "source_date": DATE,
        "status": "pass" if all_exact else "review_required",
        "scope": "Retained exact Bigster 2026-11-02 cennik Hybrid 155 voltage facts only; no PDF operations, imports or master writes.",
        "source_identity_valid": source_identity_valid,
        "expected_rows": 3,
        "actual_rows": len(expected),
        "disposition_counts": counts,
        "all_exactly_matched": all_exact,
        "dispositions": dispositions,
        "totals": {
            "facts_compared": len(expected),
            "exact_matches": counts.get("already_correct", 0),
            "master_mutations": 0,
            "pdf_operations": 0,
        },
        "input_fingerprints": [fingerprint(path, root) for path in paths],
        "scope_boundary": [
            "The 13 Bigster catalogue prices are already covered by the six-family catalogue-price comparison; they are not counted again here.",
            "Older July 2026 cennik and December 2025 brochure observations remain historical and are not promoted to current evidence.",
            "Other retained Bigster technical import specifications belong to earlier source editions and are excluded.",
            "This targeted three-row comparison is not complete Bigster printed-cell reconciliation."
        ],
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
        print("Bigster current cennik voltage row reconciliation: "
              f"{result['status'].upper()} ({totals.get('exact_matches', 0)}/{totals.get('facts_compared', 0)} exact)")
    return 0 if result["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
