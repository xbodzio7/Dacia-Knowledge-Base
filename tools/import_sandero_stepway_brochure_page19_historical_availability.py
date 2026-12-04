#!/usr/bin/env python3
"""Import the visually reconciled historical Stepway brochure page-19 availability cells."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
PACKAGE_ID = "sandero_stepway_brochure_page19_historical_availability_20261202_001"
SOURCE_CODE = "src_pl_sandero_stepway_brochure_20260202"
SOURCE_DATE = "2026-02-02"
SOURCE_SHA256 = "800e6e6df78e55e9fd3ac270dd5df26447c82830c92ced112ee83c3b44595d48"
SPEC_PATH = Path("data/imports/configuration_attribute_availability/sandero_stepway_brochure_page19_historical_20260202.json")
OUTPUT_PATH = Path("data/master/configuration_attribute_availability.csv")
SOURCE_PATH = Path("PDF/Broszury/DACIA SANDERO STEPWAY broszura 20260202.pdf")

CONFIGURATIONS = {
    "sandero_stepway_iii_essential_ecog120_manual": ("sandero_stepway_iii_essential", "manual"),
    "sandero_stepway_iii_expression_ecog120_manual": ("sandero_stepway_iii_expression", "manual"),
    "sandero_stepway_iii_expression_ecog120_automatic": ("sandero_stepway_iii_expression", "automatic"),
    "sandero_stepway_iii_extreme_ecog120_manual": ("sandero_stepway_iii_extreme", "manual"),
    "sandero_stepway_iii_extreme_ecog120_automatic": ("sandero_stepway_iii_extreme", "automatic"),
}
EXPECTED = {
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
}
EXCLUDED_ATTRIBUTE_CODE = "rear_usb_c_ports"
EXCLUDED_REASON = "owner_unresolved_component_scope"
EXCLUDED_IDS = tuple(range(10410, 10415))
STATUSES = frozenset({"standard", "optional", "not_available"})
OUTPUT_FIELDS = (
    "id", "code", "configuration_code", "attribute_code",
    "availability_status", "observation_date", "source_code", "notes",
)
SEMANTIC_FIELDS = OUTPUT_FIELDS[1:]
ATTRIBUTE_CODES = frozenset(EXPECTED)
CONFIGURATION_ORDER = tuple(CONFIGURATIONS)
ACTIVE_ID_BY_KEY = {
    (configuration, attribute): 10400 + attribute_index * len(CONFIGURATION_ORDER) + configuration_index
    for attribute_index, attribute in enumerate(("heated_front_seats", "media_display_system"))
    for configuration_index, configuration in enumerate(CONFIGURATION_ORDER)
}
EXCLUDED_ID_BY_CONFIGURATION = {
    configuration: 10410 + index
    for index, configuration in enumerate(CONFIGURATION_ORDER)
}


class ContractError(RuntimeError):
    """Raised when source, specification or master data violates the import contract."""


def read_csv(path: Path) -> list[dict[str, str]]:
    try:
        with path.open(encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            if reader.fieldnames is None:
                raise ContractError(f"missing CSV header: {path}")
            return list(reader)
    except (OSError, UnicodeDecodeError, csv.Error) as exc:
        raise ContractError(f"cannot read {path}: {exc}") from exc


def require_header(path: Path, fields: tuple[str, ...]) -> None:
    try:
        with path.open(encoding="utf-8-sig", newline="") as handle:
            header = next(csv.reader(handle), None)
    except (OSError, UnicodeDecodeError, csv.Error) as exc:
        raise ContractError(f"cannot inspect {path}: {exc}") from exc
    if header != list(fields):
        raise ContractError(f"unexpected CSV header in {path}: {header!r}")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    try:
        with path.open("rb") as handle:
            for chunk in iter(lambda: handle.read(1024 * 1024), b""):
                digest.update(chunk)
    except OSError as exc:
        raise ContractError(f"cannot read archived source {path}: {exc}") from exc
    return digest.hexdigest()


def semantic(rows: list[dict[str, str]]) -> list[tuple[str, ...]]:
    return sorted(tuple(row.get(field, "") for field in SEMANTIC_FIELDS) for row in rows)


def load_spec(root: Path) -> tuple[dict[str, Any], list[dict[str, str]]]:
    path = root / SPEC_PATH
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ContractError(f"cannot read page-19 availability specification: {exc}") from exc

    source = payload.get("source", {})
    if payload.get("schema_version") != 1 or payload.get("package_id") != PACKAGE_ID:
        raise ContractError("unexpected page-19 availability specification identity")
    expected_source = {
        "source_code": SOURCE_CODE,
        "document_date": SOURCE_DATE,
        "file_path": SOURCE_PATH.as_posix(),
        "sha256": SOURCE_SHA256,
    }
    for key, value in expected_source.items():
        if source.get(key) != value:
            raise ContractError(f"page-19 specification source {key} mismatch")

    scope = payload.get("scope", {})
    if (
        scope.get("printed_pages") != [19]
        or scope.get("availability_records") != 10
        or scope.get("original_candidate_records") != 15
        or scope.get("excluded_proposal_records") != 5
    ):
        raise ContractError("page-19 specification scope/count mismatch")
    if set(scope.get("configurations", [])) != set(CONFIGURATIONS):
        raise ContractError("page-19 specification configuration scope mismatch")
    if set(scope.get("attributes", [])) != ATTRIBUTE_CODES:
        raise ContractError("page-19 specification attribute scope mismatch")

    records = payload.get("records")
    if not isinstance(records, list) or len(records) != 10:
        raise ContractError("page-19 specification must contain exactly 10 active records")
    actual: dict[tuple[str, str], str] = {}
    seen_ids: list[int] = []
    seen_codes: set[str] = set()
    for row in records:
        try:
            key = (row["configuration_code"], row["attribute_code"])
            status = row["availability_status"]
            identifier = int(row["id"])
            seen_ids.append(identifier)
        except (KeyError, TypeError, ValueError) as exc:
            raise ContractError("malformed page-19 availability record") from exc
        if key in actual or status not in STATUSES:
            raise ContractError(f"duplicate key or invalid availability status: {key}")
        if identifier != ACTIVE_ID_BY_KEY.get(key):
            raise ContractError(f"page-19 active ID does not match its exact configuration/attribute key: {key}")
        actual[key] = status
        if row.get("observation_date") != SOURCE_DATE or row.get("source_code") != SOURCE_CODE:
            raise ContractError(f"wrong source/date on page-19 record: {key}")
        expected_code = f"{key[0]}_{key[1]}_20260202"
        if row.get("code") != expected_code or expected_code in seen_codes:
            raise ContractError(f"unexpected or duplicate observation code: {key}")
        seen_codes.add(expected_code)
        if "printed page 19" not in row.get("notes", ""):
            raise ContractError(f"missing printed-page provenance note: {key}")

    expected = {
        (configuration, attribute): status
        for attribute, configurations in EXPECTED.items()
        for configuration, status in configurations.items()
    }
    if actual != expected:
        raise ContractError("page-19 availability markers differ from the reviewed visual crosswalk")
    if sorted(seen_ids) != list(range(10400, 10410)):
        raise ContractError("page-19 active IDs must be the exact contiguous range 10400-10409")

    excluded = payload.get("excluded_proposal_records")
    metadata = payload.get("exclusion_metadata")
    if not isinstance(excluded, list) or len(excluded) != 5:
        raise ContractError("page-19 specification must preserve exactly five excluded USB-C proposal records")
    if metadata != {
        "count": 5,
        "attribute_code": EXCLUDED_ATTRIBUTE_CODE,
        "reason": EXCLUDED_REASON,
        "status": "excluded_not_importable",
        "original_candidate_ids": list(EXCLUDED_IDS),
    }:
        raise ContractError("page-19 USB-C exclusion metadata changed")
    excluded_ids: list[int] = []
    excluded_keys: set[tuple[str, str]] = set()
    for row in excluded:
        if set(row) != set(OUTPUT_FIELDS):
            raise ContractError("excluded USB-C proposal record fields changed")
        try:
            identifier = int(row["id"])
            configuration = row["configuration_code"]
            status = row["availability_status"]
        except (KeyError, TypeError, ValueError) as exc:
            raise ContractError("malformed excluded USB-C proposal record") from exc
        grade = configuration.split("_")[3].capitalize() if configuration in CONFIGURATIONS else ""
        expected_status = "optional" if grade == "Essential" else "standard"
        marker = "o" if grade == "Essential" else "•"
        expected_note = (
            f'Official Dacia Sandero Stepway brochure, printed page 19, row "Tylne gniazda USB-C", '
            f'{grade} grade column. Original marker "{marker}" is interpreted using the page-19 legend '
            '(• standard, o optional); this is a historical 2026-02-02 observation, not the later '
            '2026-07-03 price-list state.'
        )
        key = (configuration, row.get("attribute_code", ""))
        if (
            identifier != EXCLUDED_ID_BY_CONFIGURATION.get(configuration)
            or key in excluded_keys
            or row.get("attribute_code") != EXCLUDED_ATTRIBUTE_CODE
            or status != expected_status
            or grade not in {"Essential", "Expression", "Extreme"}
            or row.get("code") != f"{configuration}_{EXCLUDED_ATTRIBUTE_CODE}_20260202"
            or row.get("observation_date") != SOURCE_DATE
            or row.get("source_code") != SOURCE_CODE
            or row.get("notes") != expected_note
        ):
            raise ContractError("excluded USB-C proposal record changed or is outside its original scope")
        excluded_ids.append(identifier)
        excluded_keys.add(key)
    if sorted(excluded_ids) != list(EXCLUDED_IDS) or len(excluded_keys) != 5:
        raise ContractError("excluded USB-C proposal IDs/natural keys must remain the exact five original candidates")
    if any(row.get("attribute_code") == EXCLUDED_ATTRIBUTE_CODE for row in records):
        raise ContractError("USB-C must not appear in active page-19 import records")

    non_imports = {
        row.get("attribute_code"): row.get("status")
        for row in payload.get("explicit_non_imports", [])
    }
    if non_imports != {"navigation_system": "deferred", "centre_console_variant": "deferred"}:
        raise ContractError("page-19 explicit non-import decisions changed")
    if payload.get("historical_policy", {}).get("application_status") != "prepared_not_applied":
        raise ContractError("page-19 proposal must remain explicitly prepared_not_applied")
    return payload, records


def validate_environment(root: Path, payload: dict[str, Any]) -> None:
    source_path = root / SOURCE_PATH
    if sha256(source_path) != SOURCE_SHA256:
        raise ContractError("archived Stepway brochure SHA-256 mismatch")

    sources = {row["code"]: row for row in read_csv(root / "data/master/sources.csv")}
    source = sources.get(SOURCE_CODE)
    declared = payload["source"]
    if not source or source.get("status") != "active":
        raise ContractError("registered Stepway brochure source is missing or inactive")
    for field, spec_field in (
        ("sha256", "sha256"),
        ("file_path", "file_path"),
        ("external_reference", "url"),
        ("document_date", "document_date"),
    ):
        if source.get(field) != declared.get(spec_field):
            raise ContractError(f"registered Stepway source {field} differs from specification")

    links = {
        row["configuration_code"]
        for row in read_csv(root / "data/master/source_configurations.csv")
        if row["source_code"] == SOURCE_CODE
    }
    if links != set(CONFIGURATIONS):
        raise ContractError("registered brochure source/configuration links differ from exact five-config scope")

    configurations = {row["code"]: row for row in read_csv(root / "data/master/configurations.csv")}
    for code, (version, gearbox) in CONFIGURATIONS.items():
        row = configurations.get(code)
        if (
            not row
            or row.get("status") != "active"
            or row.get("version_code") != version
            or row.get("powertrain_label") != "Eco-G 120"
            or row.get("transmission_type") != gearbox
        ):
            raise ContractError(f"missing or incompatible exact Stepway configuration: {code}")

    attributes = {row["code"]: row for row in read_csv(root / "data/master/attributes.csv")}
    for code in ATTRIBUTE_CODES:
        row = attributes.get(code)
        if not row or row.get("status") != "active" or row.get("data_type") != "boolean":
            raise ContractError(f"missing, inactive or non-boolean attribute: {code}")

    active_statuses = {
        row["code"]
        for row in read_csv(root / "data/master/enums/equipment_availability_statuses.csv")
        if row.get("status") == "active"
    }
    if not STATUSES <= active_statuses:
        raise ContractError("required availability status vocabulary is not active")


def validate_existing_id_mapping(
    expected_records: list[dict[str, str]],
    actual_rows: list[dict[str, str]],
) -> None:
    """Require each stored ID to remain attached to its exact natural key."""
    key_fields = ("configuration_code", "attribute_code", "observation_date", "source_code")
    expected_by_key = {
        tuple(row[field] for field in key_fields): str(row["id"])
        for row in expected_records
    }
    actual_by_key: dict[tuple[str, ...], str] = {}
    for row in actual_rows:
        key = tuple(row.get(field, "") for field in key_fields)
        if key in actual_by_key:
            raise ContractError("duplicate Stepway page-19 natural key in stored observations")
        actual_by_key[key] = str(row.get("id", ""))
    if actual_by_key != expected_by_key:
        raise ContractError("stored Stepway page-19 IDs are not attached to their exact natural keys")


def plan_import(root: Path = ROOT) -> list[dict[str, str]]:
    payload, records = load_spec(root)
    validate_environment(root, payload)
    output = root / OUTPUT_PATH
    require_header(output, OUTPUT_FIELDS)
    current = read_csv(output)

    expected_semantic = semantic(records)
    expected_keys = {
        (row["configuration_code"], row["attribute_code"], row["observation_date"], row["source_code"])
        for row in records
    }
    actual_rows = [
        row for row in current
        if row.get("source_code") == SOURCE_CODE and row.get("observation_date") == SOURCE_DATE
    ]
    actual_semantic = semantic(actual_rows)
    if len(actual_semantic) != len(set(actual_semantic)):
        raise ContractError("duplicate Stepway page-19 source/date rows already exist")
    if actual_rows:
        if len(actual_rows) != len(records) or actual_semantic != expected_semantic:
            raise ContractError("partial or conflicting Stepway page-19 observations already exist")
        try:
            actual_ids = sorted(int(row["id"]) for row in actual_rows)
            expected_ids = sorted(int(row["id"]) for row in records)
        except (KeyError, ValueError) as exc:
            raise ContractError("stored Stepway page-19 IDs must be integers") from exc
        if actual_ids != expected_ids:
            raise ContractError("stored Stepway page-19 IDs differ from the exact specification")
        validate_existing_id_mapping(records, actual_rows)
        return []

    existing_keys = {
        (row["configuration_code"], row["attribute_code"], row["observation_date"], row["source_code"])
        for row in current
    }
    if expected_keys & existing_keys:
        raise ContractError("one or more Stepway page-19 natural keys already exist under another code")
    ids = {row["id"] for row in current}
    codes = {row["code"] for row in current}
    if any(str(row["id"]) in ids or row["code"] in codes for row in records):
        raise ContractError("one or more proposed Stepway page-19 IDs/codes already exist")
    try:
        maximum_id = max(int(row["id"]) for row in current)
    except (KeyError, ValueError) as exc:
        raise ContractError("availability master contains a non-integer ID") from exc
    if maximum_id != 10399:
        raise ContractError(f"expected availability master maximum ID 10399, found {maximum_id}")
    if [int(row["id"]) for row in records] != list(range(maximum_id + 1, maximum_id + 11)):
        raise ContractError("active page-19 IDs no longer form the exact current master suffix")
    return records


def check_import(root: Path = ROOT) -> None:
    missing = plan_import(root)
    if missing:
        raise ContractError(f"expected 10 stored Stepway page-19 observations; found {len(missing)} missing")
    print("Stepway page-19 historical availability: PASS (10 exact source/date observations)")


def apply_import(root: Path = ROOT) -> None:
    missing = plan_import(root)
    if not missing:
        print("Stepway page-19 historical availability already matches the contract.")
        return
    output = root / OUTPUT_PATH
    current = read_csv(output)
    updated = current + missing
    temporary = output.with_name(f".{output.name}.tmp-{os.getpid()}")
    try:
        with temporary.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=OUTPUT_FIELDS, lineterminator="\n")
            writer.writeheader()
            writer.writerows(updated)
        os.replace(temporary, output)
    except OSError as exc:
        temporary.unlink(missing_ok=True)
        raise ContractError(f"cannot atomically update availability master: {exc}") from exc
    check_import(root)
    print("Imported 10 historical Stepway page-19 availability observations.")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--plan", action="store_true", help="validate and show the unapplied source-bounded plan")
    mode.add_argument("--check", action="store_true", help="require all 10 active observations to be present exactly")
    mode.add_argument("--apply", action="store_true", help="append the 10 active observations after full contract validation")
    args = parser.parse_args()
    try:
        if args.plan:
            rows = plan_import()
            print(f"Stepway page-19 historical availability plan: PASS ({len(rows)} rows to add)")
        elif args.check:
            check_import()
        else:
            apply_import()
        return 0
    except (ContractError, OSError, ValueError, KeyError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
