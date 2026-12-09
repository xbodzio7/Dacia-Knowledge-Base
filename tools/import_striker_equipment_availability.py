#!/usr/bin/env python3
"""Import the exact Striker MY26 cennik equipment matrix for pages 3–5."""
from __future__ import annotations

import argparse
import csv
import hashlib
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MASTER = ROOT / "data" / "master"
SOURCE = ROOT / "PDF" / "Cenniki" / "striker-price.pdf"
SOURCE_SHA256 = "d9e1e874ceaf2b65faf37650ad7be4b9a7c9710ee1d09cbdee5856c286e62d35"
SOURCE_CODE = "src_pl_striker_price_my26_20261102"
DATE = "2026-11-02"
SPEC = ROOT / "data" / "imports" / "striker_my26_equipment_page3_5_20261102.csv"
OUTPUT = MASTER / "configuration_attribute_availability.csv"
SPEC_FIELDS = ("configuration_code", "attribute_code", "availability_status", "source_page", "source_label", "normalization_notes")
OUTPUT_FIELDS = ("id", "code", "configuration_code", "attribute_code", "availability_status", "observation_date", "source_code", "notes")
CONFIGURATION_VERSIONS = {
    "striker_essential_mildhybridg140_4x2_manual": "striker_essential",
    "striker_expression_mildhybridg140_4x2_manual": "striker_expression",
    "striker_expression_mildhybridg140_4x2_automatic": "striker_expression",
    "striker_extreme_mildhybridg140_4x2_automatic": "striker_extreme",
    "striker_journey_mildhybridg140_4x2_automatic": "striker_journey",
    "striker_expression_hybrid150_4x4_automatic": "striker_expression",
    "striker_extreme_hybrid150_4x4_automatic": "striker_extreme",
    "striker_journey_hybrid150_4x4_automatic": "striker_journey",
    "striker_expression_hybrid155_4x2_automatic": "striker_expression",
    "striker_extreme_hybrid155_4x2_automatic": "striker_extreme",
    "striker_journey_hybrid155_4x2_automatic": "striker_journey",
}
STATUSES = frozenset({"standard", "optional", "not_available", "package"})
EXPECTED_ROWS = 682
EXPECTED_ATTRIBUTES = 62
EXPECTED_STATUS_COUNTS = {"standard": 514, "not_available": 82, "optional": 4, "package": 82}
EXPECTED_FIRST_ID = 10410
EXPECTED_LAST_ID = 11091


class ContractError(RuntimeError):
    """Raised when the source or stored Striker matrix violates its contract."""


def read_rows(path: Path) -> list[dict[str, str]]:
    try:
        with path.open(encoding="utf-8-sig", newline="") as stream:
            reader = csv.DictReader(stream)
            if reader.fieldnames is None:
                raise ContractError(f"missing CSV header: {path}")
            return list(reader)
    except (OSError, UnicodeDecodeError, csv.Error) as exc:
        raise ContractError(f"cannot read {path}: {exc}") from exc


def require_header(path: Path, fields: tuple[str, ...]) -> None:
    try:
        with path.open(encoding="utf-8-sig", newline="") as stream:
            header = next(csv.reader(stream), None)
    except (OSError, UnicodeDecodeError, csv.Error) as exc:
        raise ContractError(f"cannot inspect {path}: {exc}") from exc
    if header != list(fields):
        raise ContractError(f"unexpected CSV header in {path}: {header!r}")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    try:
        with path.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(chunk)
    except OSError as exc:
        raise ContractError(f"cannot read archived source {path}: {exc}") from exc
    return digest.hexdigest()


def load_spec() -> list[dict[str, str]]:
    require_header(SPEC, SPEC_FIELDS)
    rows = read_rows(SPEC)
    if len(rows) != EXPECTED_ROWS:
        raise ContractError(f"expected {EXPECTED_ROWS} matrix cells, found {len(rows)}")
    keys: set[tuple[str, str]] = set()
    for row in rows:
        key = (row["configuration_code"].strip(), row["attribute_code"].strip())
        if key in keys or not all(key):
            raise ContractError(f"blank or duplicate Striker matrix key: {key!r}")
        keys.add(key)
        if key[0] not in CONFIGURATION_VERSIONS:
            raise ContractError(f"configuration outside exact Striker scope: {key[0]}")
        if row["availability_status"] not in STATUSES:
            raise ContractError(f"invalid availability status for {key}: {row['availability_status']}")
        if row["source_page"] not in {"3", "4", "5"}:
            raise ContractError(f"invalid source page for {key}: {row['source_page']}")
        if not row["source_label"].strip() or not row["normalization_notes"].strip():
            raise ContractError(f"missing source evidence or normalization note for {key}")
    if len({row["attribute_code"] for row in rows}) != EXPECTED_ATTRIBUTES:
        raise ContractError("Striker matrix attribute count differs from the reviewed contract")
    per_configuration = Counter(row["configuration_code"] for row in rows)
    if per_configuration != Counter({code: EXPECTED_ATTRIBUTES for code in CONFIGURATION_VERSIONS}):
        raise ContractError("each of the 11 exact configurations must have 62 matrix cells")
    if dict(Counter(row["availability_status"] for row in rows)) != EXPECTED_STATUS_COUNTS:
        raise ContractError("Striker status distribution differs from the reviewed matrix")
    return rows


def generated_rows() -> list[dict[str, str]]:
    if sha256(SOURCE) != SOURCE_SHA256:
        raise ContractError("archived Striker cennik SHA-256 mismatch")
    configurations = {row["code"]: row for row in read_rows(MASTER / "configurations.csv")}
    if any(code not in configurations or configurations[code].get("status") != "active" or configurations[code].get("version_code") != version for code, version in CONFIGURATION_VERSIONS.items()):
        raise ContractError("one or more exact Striker configurations are missing, inactive or changed")
    source_links = {(row["source_code"], row["configuration_code"]) for row in read_rows(MASTER / "source_configurations.csv")}
    if any((SOURCE_CODE, code) not in source_links for code in CONFIGURATION_VERSIONS):
        raise ContractError("an exact Striker source/configuration link is missing")
    version_links = {(row["source_code"], row["version_code"]) for row in read_rows(MASTER / "source_versions.csv")}
    if any((SOURCE_CODE, version) not in version_links for version in CONFIGURATION_VERSIONS.values()):
        raise ContractError("an exact Striker source/version link is missing")

    attributes = {row["code"]: row for row in read_rows(MASTER / "attributes.csv")}
    spec = load_spec()
    for code in {row["attribute_code"] for row in spec}:
        attr = attributes.get(code)
        if not attr or attr.get("status") != "active" or attr.get("data_type") != "boolean":
            raise ContractError(f"attribute is missing, inactive or not boolean: {code}")
    active_statuses = {row["code"] for row in read_rows(MASTER / "enums" / "equipment_availability_statuses.csv") if row.get("status") == "active"}
    if not STATUSES <= active_statuses:
        raise ContractError("one or more required availability statuses are not active")

    result = []
    for row in spec:
        note = f"Official Polish Striker MY26 cennik, printed page {row['source_page']}: {row['source_label']}. {row['normalization_notes']}"
        result.append({
            "code": f"{row['configuration_code']}_{row['attribute_code']}_20261102",
            "configuration_code": row["configuration_code"],
            "attribute_code": row["attribute_code"],
            "availability_status": row["availability_status"],
            "observation_date": DATE,
            "source_code": SOURCE_CODE,
            "notes": note,
        })
    return result


def semantic(rows: list[dict[str, str]]) -> list[tuple[str, ...]]:
    return sorted(tuple(row.get(field, "") for field in OUTPUT_FIELDS[1:]) for row in rows)


def stored_rows() -> tuple[list[dict[str, str]], list[dict[str, str]]]:
    require_header(OUTPUT, OUTPUT_FIELDS)
    current = read_rows(OUTPUT)
    selected = [row for row in current if row.get("source_code") == SOURCE_CODE and row.get("observation_date") == DATE]
    return current, selected


def check() -> None:
    _, actual = stored_rows()
    expected = generated_rows()
    if len(actual) != EXPECTED_ROWS or semantic(actual) != semantic(expected):
        raise ContractError("stored Striker equipment rows differ from the exact page-3/4/5 matrix contract")
    ids = [int(row["id"]) for row in actual]
    if ids != list(range(EXPECTED_FIRST_ID, EXPECTED_LAST_ID + 1)):
        raise ContractError(f"Striker availability IDs must be contiguous {EXPECTED_FIRST_ID}-{EXPECTED_LAST_ID}")


def apply() -> None:
    current, actual = stored_rows()
    expected = generated_rows()
    if actual:
        if len(actual) == EXPECTED_ROWS and semantic(actual) == semantic(expected):
            check()
            return
        raise ContractError("partial or conflicting Striker source/date rows already exist; refusing append")
    ids = [int(row["id"]) for row in current]
    next_id = max(ids, default=0) + 1
    if next_id != EXPECTED_FIRST_ID:
        raise ContractError(f"expected next availability ID {EXPECTED_FIRST_ID}, found {next_id}")
    with OUTPUT.open("a", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=OUTPUT_FIELDS, lineterminator="\n")
        for index, row in enumerate(expected, start=EXPECTED_FIRST_ID):
            writer.writerow({"id": str(index), **row})
    check()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--apply", action="store_true")
    mode.add_argument("--check", action="store_true")
    args = parser.parse_args()
    try:
        if args.apply:
            apply()
        check()
        print(f"PASS: {EXPECTED_ROWS} Striker equipment availability rows across {EXPECTED_ATTRIBUTES} attributes and 11 exact configurations")
        return 0
    except (ContractError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
