#!/usr/bin/env python3
"""Read-only row-level reconciliation of Jogger MY26 current-cennik special paint mappings."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
SOURCE = "src_pl_jogger_price_my26_20261102"
DATE = "2026-11-02"
SOURCE_SHA256 = "94324e97d00e825ed537b525052dacfc436b57984880585e087852411b65a5da"
CURRENT_SOURCE = "src_pl_jogger_price_my26_20261208"
CURRENT_DATE = "2026-12-08"
CURRENT_SOURCE_SHA256 = "80ec9c34596011521d115ce32345615fdd19902fb3b0541c88e7f7fef48824da"
ITEM = "jogger_special_nonmetallic_paint_option"
IMPORT_PATH = "data/imports/jogger_commercial_item_configurations_20261102.csv"
MASTER_PATH = "data/master/commercial_item_configurations.csv"
SOURCE_REGISTRY_PATH = "data/master/sources.csv"
PRIORITY_PATH = "data/source_intake/official_cennik_source_priority_20261215.json"
KEYS = ("commercial_item_code", "configuration_code", "source_code", "price_date")
VALUES = ("availability_status", "amount", "currency_code")


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def fingerprint(path: Path, root: Path = ROOT) -> dict[str, str]:
    data = path.read_bytes()
    return {
        "path": str(path.relative_to(root)),
        "sha256": hashlib.sha256(data).hexdigest(),
        "git_blob_sha": hashlib.sha1(
            b"blob " + str(len(data)).encode() + b"\0" + data
        ).hexdigest(),
    }


def reconcile(root: Path = ROOT) -> dict[str, Any]:
    paths = [root / IMPORT_PATH, root / MASTER_PATH, root / SOURCE_REGISTRY_PATH, root / PRIORITY_PATH]
    missing = [str(path.relative_to(root)) for path in paths if not path.is_file()]
    if missing:
        return {"status": "blocked_missing_inputs", "missing_inputs": missing}

    imported = [
        row for row in read_csv(paths[0])
        if row.get("source_code") == SOURCE
        and row.get("price_date") == DATE
        and row.get("commercial_item_code") == ITEM
    ]
    master = read_csv(paths[1])
    registry = [row for row in read_csv(paths[2]) if row.get("code") == SOURCE]
    manifest = json.loads(paths[3].read_text(encoding="utf-8"))
    manifest_rows = [
        row for row in manifest.get("historical_sources", [])
        if row.get("source_code") == SOURCE
    ]
    current_manifest_rows = [
        row for row in manifest.get("current_sources", [])
        if row.get("source_code") == CURRENT_SOURCE
    ]
    registry_valid = (
        len(registry) == 1
        and registry[0].get("document_date") == DATE
        and registry[0].get("sha256") == SOURCE_SHA256
        and registry[0].get("file_path") == "PDF/Cenniki/DACIA JOGGER cennik MY26 20261102.pdf"
    )
    manifest_valid = (
        len(manifest_rows) == 1
        and manifest_rows[0].get("document_date") == DATE
        and manifest_rows[0].get("sha256") == SOURCE_SHA256
        and manifest_rows[0].get("temporal_role") == "historical"
        and manifest_rows[0].get("superseded_by") == CURRENT_SOURCE
        and len(current_manifest_rows) == 1
        and current_manifest_rows[0].get("document_date") == CURRENT_DATE
        and current_manifest_rows[0].get("sha256") == CURRENT_SOURCE_SHA256
        and current_manifest_rows[0].get("temporal_role") == "current"
    )

    norm = lambda value: "" if value is None else str(value).strip()
    counts: dict[str, int] = {}
    dispositions = []
    for fact in imported:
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

    contract_valid = (
        len(imported) == 12
        and all(row.get("amount") == "2800" for row in imported)
        and all(row.get("availability_status") == "optional" for row in imported)
        and all(row.get("currency_code") == "PLN" for row in imported)
        and all(row.get("source_page") == "3" for row in imported)
        and all(row.get("source_label") == "Lakier niemetalizowany / niemetalizowany specjalny" for row in imported)
        and len({row.get("configuration_code") for row in imported}) == 12
    )
    all_exact = contract_valid and registry_valid and manifest_valid and counts == {"already_correct": 12}
    return {
        "schema_version": 1,
        "report_id": "jogger_my26_current_cennik_paint_row_reconciliation_20261217_001",
        "source_code": SOURCE,
        "source_date": DATE,
        "status": "pass" if all_exact else "review_required",
        "scope": "Exact retained current-source page-3 special non-metallic paint mappings only; no PDF operations, imports or master writes.",
        "source_registry_valid": registry_valid,
        "temporal_manifest_valid": manifest_valid,
        "contract_valid": contract_valid,
        "expected_rows": 12,
        "actual_rows": len(imported),
        "disposition_counts": counts,
        "all_exactly_matched": all_exact,
        "dispositions": dispositions,
        "totals": {
            "facts_compared": len(imported),
            "exact_matches": counts.get("already_correct", 0),
            "master_mutations": 0,
            "pdf_operations": 0,
        },
        "input_fingerprints": [fingerprint(path, root) for path in paths],
        "scope_boundary": [
            "The 11 Jogger catalogue prices are covered by the existing six-family price comparison and are not repeated.",
            "The 2026-10-01 metallic-paint pair and historical paint mapping remain unresolved and are not changed.",
            "No named paint colour or additional grade applicability is inferred.",
            "The retained technical table is dated 2026-10-01; it is not re-labelled as a 2026-11-02 technical observation.",
            "This targeted comparison is not complete Jogger printed-cell reconciliation."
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
        print(
            "Jogger current cennik paint row reconciliation: "
            f"{result['status'].upper()} "
            f"({totals.get('exact_matches', 0)}/{totals.get('facts_compared', 0)} exact)"
        )
    return 0 if result["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
