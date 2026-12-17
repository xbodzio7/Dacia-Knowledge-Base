#!/usr/bin/env python3
"""Read-only row-level reconciliation of retained Duster MY26 current-cennik option mappings."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
SOURCE = "src_pl_duster_price_my26_20261102"
DATE = "2026-11-02"
IMPORT_PATH = "data/imports/duster_price_list_20261102_mappings.csv"
MASTER_PATH = "data/master/commercial_item_configurations.csv"
KEYS = ("commercial_item_code", "configuration_code", "source_code", "price_date")
VALUES = ("availability_status", "amount", "currency_code")


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def fingerprint(path: Path) -> dict[str, str]:
    data = path.read_bytes()
    return {
        "path": str(path.relative_to(ROOT)),
        "sha256": hashlib.sha256(data).hexdigest(),
        "git_blob_sha": hashlib.sha1(
            b"blob " + str(len(data)).encode() + b"\0" + data
        ).hexdigest(),
    }


def reconcile(root: Path = ROOT) -> dict[str, Any]:
    import_path = root / IMPORT_PATH
    master_path = root / MASTER_PATH
    missing = [str(path.relative_to(root)) for path in (import_path, master_path) if not path.is_file()]
    if missing:
        return {"status": "blocked_missing_inputs", "missing_inputs": missing}

    expected = [
        row for row in read_csv(import_path)
        if row.get("source_code") == SOURCE and row.get("price_date") == DATE
    ]
    master = read_csv(master_path)
    dispositions = []
    counts: dict[str, int] = {}
    norm = lambda value: "" if value is None else str(value).strip()
    for fact in expected:
        candidates = [
            row for row in master
            if all(norm(row.get(key)) == norm(fact.get(key)) for key in KEYS)
        ]
        exact = [
            row for row in candidates
            if all(norm(row.get(value)) == norm(fact.get(value)) for value in VALUES)
        ]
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

    count_valid = len(expected) == 64
    all_exact = count_valid and counts == {"already_correct": 64}
    return {
        "schema_version": 1,
        "report_id": "duster_my26_current_cennik_option_mapping_reconciliation_20261217_001",
        "source_code": SOURCE,
        "source_date": DATE,
        "status": "pass" if all_exact else "review_required",
        "scope": "Exact retained current-source option-to-configuration price mappings only; no PDF operations, imports or master writes.",
        "expected_rows": 64,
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
        "input_fingerprints": [fingerprint(import_path), fingerprint(master_path)],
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
        print(
            "Duster current cennik option mapping reconciliation: "
            f"{result['status'].upper()} "
            f"({totals.get('exact_matches', 0)}/{totals.get('facts_compared', 0)} exact)"
        )
    return 0 if result["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
