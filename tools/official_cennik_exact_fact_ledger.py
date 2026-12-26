#!/usr/bin/env python3
"""Build a read-only exact-fact ledger from retained current-cennik import specs.

Only rows tied to the six manifest-selected current sources or three explicitly
retained technical sources reused by current editions are considered. Existing
PDFs, page reviews and source extracts are reused; this module never extracts or
renders source files or writes to master data.
"""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
from typing import Any

# The current Jogger edition reuses pages 2–8 from November; the current
# Bigster cennik explicitly dates its technical table to the verified October
# source. These two source codes are retained technical evidence, not current
# price-edition selectors.
REUSED_TECHNICAL_SOURCE_CODES = {
    "src_pl_duster_price_my26_20260901",
    "src_pl_jogger_price_my26_20261102",
    "src_pl_bigster_price_my26_20261001",
}

# These retained cennik equipment matrices predate the source_code column.
# Their provenance is fixed by the exact source-specific filename and is
# independently checked against the source registry and master natural keys.
CSV_SOURCE_CODE_BY_PATH = {
    "data/imports/bigster_equipment_availability_20261001.csv": "src_pl_bigster_price_my26_20261001",
    "data/imports/striker_my26_equipment_page3_5_20261102.csv": "src_pl_striker_price_my26_20261102",
}

MASTER_PATHS = {
    "configuration_attribute_values": "data/master/configuration_attribute_values.csv",
    "configuration_attribute_value_ranges": "data/master/configuration_attribute_value_ranges.csv",
    "configuration_attribute_availability": "data/master/configuration_attribute_availability.csv",
    "commercial_item_configurations": "data/master/commercial_item_configurations.csv",
}


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _blob_sha(path: Path) -> str:
    data = path.read_bytes()
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + bytes([0]) + data).hexdigest()


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def _normal(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value).strip()


def _fact(kind: str, row: dict[str, Any], spec: dict[str, Any], path: str,
          source_dates: dict[str, str], current_source_codes: set[str]) -> dict[str, Any] | None:
    source = _normal(row.get("source_code") or spec.get("source_code"))
    if not source or source not in source_dates:
        return None
    config = _normal(row.get("configuration_code"))
    if not config:
        return None
    common = {
        "kind": kind,
        "configuration_code": config,
        "source_code": source,
        "source_role": "current" if source in current_source_codes else "reused_technical",
        "observation_date": _normal(row.get("observation_date") or spec.get("observation_date") or source_dates[source]),
        "source_page": row.get("source_page") or spec.get("source_page"),
        "source_text": _normal(row.get("source_text") or row.get("source_label") or row.get("notes")),
        "spec_path": path,
    }
    if kind == "configuration_attribute_values":
        common.update({
            "attribute_code": _normal(row.get("attribute_code") or spec.get("attribute_code")),
            "fuel_type_code": _normal(row.get("fuel_type_code") or spec.get("fuel_type_code")),
            "gear_number": _normal(row.get("gear_number")),
            "value": _normal(row.get("value")),
        })
        if not common["attribute_code"] or not common["value"]:
            return None
    elif kind == "configuration_attribute_value_ranges":
        common.update({
            "attribute_code": _normal(row.get("attribute_code") or spec.get("attribute_code")),
            "fuel_type_code": _normal(row.get("fuel_type_code") or spec.get("fuel_type_code")),
            "minimum_value": _normal(row.get("minimum_value")),
            "maximum_value": _normal(row.get("maximum_value")),
            "lower_inclusive": _normal(row.get("lower_inclusive")),
            "upper_inclusive": _normal(row.get("upper_inclusive")),
        })
        if not common["attribute_code"] or not common["minimum_value"] or not common["maximum_value"]:
            return None
    elif kind == "configuration_attribute_availability":
        common.update({
            "attribute_code": _normal(row.get("attribute_code")),
            "availability_status": _normal(row.get("availability_status")),
        })
        if not common["attribute_code"] or not common["availability_status"]:
            return None
    elif kind == "commercial_item_configurations":
        common.update({
            "commercial_item_code": _normal(row.get("commercial_item_code")),
            "availability_status": _normal(row.get("availability_status")),
            "amount": _normal(row.get("amount")),
            "currency_code": _normal(row.get("currency_code")),
            "price_date": _normal(row.get("price_date") or common["observation_date"]),
        })
        if not common["commercial_item_code"] or not common["availability_status"]:
            return None
    else:
        return None
    return common


def _key(fact: dict[str, Any]) -> tuple[str, ...]:
    kind = fact["kind"]
    if kind == "configuration_attribute_values":
        fields = ("configuration_code", "attribute_code", "fuel_type_code", "gear_number", "observation_date", "source_code")
    elif kind == "configuration_attribute_value_ranges":
        fields = ("configuration_code", "attribute_code", "fuel_type_code", "observation_date", "source_code")
    elif kind == "configuration_attribute_availability":
        fields = ("configuration_code", "attribute_code", "observation_date", "source_code")
    else:
        fields = ("commercial_item_code", "configuration_code", "price_date", "source_code")
    return (kind, *(fact.get(field, "") for field in fields))


def _payload(fact: dict[str, Any]) -> tuple[str, ...]:
    kind = fact["kind"]
    if kind == "configuration_attribute_values":
        fields = ("value",)
    elif kind == "configuration_attribute_value_ranges":
        fields = ("minimum_value", "maximum_value", "lower_inclusive", "upper_inclusive")
    elif kind == "configuration_attribute_availability":
        fields = ("availability_status",)
    else:
        fields = ("availability_status", "amount", "currency_code")
    return tuple(fact.get(field, "") for field in fields)


def _master_key(kind: str, row: dict[str, str]) -> tuple[str, ...]:
    shaped = {"kind": kind, **row}
    return _key(shaped)


def _master_payload(kind: str, row: dict[str, str]) -> tuple[str, ...]:
    shaped = {"kind": kind, **row}
    return _payload(shaped)


def build_exact_fact_ledger(root: Path, manifest: dict[str, Any]) -> dict[str, Any]:
    """Compare retained import-spec facts with current master natural keys."""
    current_sources = manifest.get("current_sources", [])
    current_dates = {item["source_code"]: item["document_date"] for item in current_sources}
    reused_dates = {
        item["source_code"]: item["document_date"]
        for item in manifest.get("historical_sources", [])
        if item.get("source_code") in REUSED_TECHNICAL_SOURCE_CODES
    }
    source_dates = {**current_dates, **reused_dates}
    current_source_codes = set(current_dates)
    facts: list[dict[str, Any]] = []
    fingerprints: dict[str, dict[str, str]] = {}

    json_specs = (
        ("configuration_values", "configuration_attribute_values"),
        ("configuration_value_ranges", "configuration_attribute_value_ranges"),
        ("configuration_attribute_availability", "configuration_attribute_availability"),
    )
    for directory, kind in json_specs:
        for path in sorted((root / "data/imports" / directory).glob("*.json")):
            try:
                spec = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                continue
            rows = spec.get("rows", [])
            selected = [
                _fact(kind, row, spec, path.relative_to(root).as_posix(), source_dates, current_source_codes)
                for row in rows if isinstance(row, dict)
            ]
            selected = [item for item in selected if item is not None]
            if selected:
                fingerprints[path.relative_to(root).as_posix()] = {
                    "sha256": _sha256(path), "git_blob_sha": _blob_sha(path)
                }
                facts.extend(selected)

    # Root-level CSV import packages hold cennik equipment and commercial matrices.
    for path in sorted((root / "data/imports").glob("*.csv")):
        try:
            rows = _read_csv(path)
        except (OSError, csv.Error, UnicodeError):
            continue
        if not rows:
            continue
        relative = path.relative_to(root).as_posix()
        fixed_source = CSV_SOURCE_CODE_BY_PATH.get(relative)
        if "source_code" not in rows[0] and fixed_source is None:
            continue
        selected: list[dict[str, Any]] = []
        for original_row in rows:
            row = original_row
            source = _normal(row.get("source_code") or fixed_source)
            if source not in source_dates:
                continue
            if not row.get("source_code") and fixed_source:
                row = {**row, "source_code": fixed_source}
            if "commercial_item_code" in row:
                # Historical technical sources are reused only for technical
                # values/ranges/equipment, never for superseded price mappings.
                if source not in current_source_codes:
                    continue
                kind = "commercial_item_configurations"
            elif "attribute_code" in row and "availability_status" in row:
                kind = "configuration_attribute_availability"
            else:
                continue
            item = _fact(kind, row, {}, path.relative_to(root).as_posix(), source_dates, current_source_codes)
            if item is not None:
                selected.append(item)
        if selected:
            fingerprints[path.relative_to(root).as_posix()] = {
                "sha256": _sha256(path), "git_blob_sha": _blob_sha(path)
            }
            facts.extend(selected)

    # Merge repeated spec declarations for the same fact without double-counting them.
    unique: dict[tuple[Any, ...], dict[str, Any]] = {}
    duplicate_spec_declarations = 0
    for fact in facts:
        identity = (_key(fact), _payload(fact))
        if identity in unique:
            duplicate_spec_declarations += 1
            if fact["spec_path"] not in unique[identity]["spec_paths"]:
                unique[identity]["spec_paths"].append(fact["spec_path"])
        else:
            unique[identity] = {**fact, "spec_paths": [fact["spec_path"]]}
    facts = list(unique.values())

    master_tables = {
        kind: _read_csv(root / relative)
        for kind, relative in MASTER_PATHS.items()
    }
    indexed: dict[str, dict[tuple[str, ...], list[dict[str, str]]]] = {}
    for kind, rows in master_tables.items():
        table: dict[tuple[str, ...], list[dict[str, str]]] = {}
        for row in rows:
            table.setdefault(_master_key(kind, row), []).append(row)
        indexed[kind] = table

    dispositions: list[dict[str, Any]] = []
    for fact in facts:
        candidates = indexed[fact["kind"]].get(_key(fact), [])
        exact = [row for row in candidates if _master_payload(fact["kind"], row) == _payload(fact)]
        if len(candidates) > 1:
            disposition = "duplicate_master_key"
        elif len(exact) == 1:
            disposition = "already_correct"
        elif len(candidates) == 1:
            disposition = "requires_update"
        else:
            disposition = "missing_importable"
        dispositions.append({
            **fact,
            "master_match_count": len(candidates),
            "exact_match_count": len(exact),
            "master_row_ids": [row.get("id") for row in candidates],
            "disposition": disposition,
        })

    counts: dict[str, int] = {}
    by_kind: dict[str, dict[str, int]] = {}
    for item in dispositions:
        disposition = item["disposition"]
        counts[disposition] = counts.get(disposition, 0) + 1
        group = by_kind.setdefault(item["kind"], {})
        group[disposition] = group.get(disposition, 0) + 1

    # Reused technical sources must remain immutable and hash-verified even
    # though their price/commercial edition is historical.
    source_registry = _read_csv(root / "data/master/sources.csv")
    reused_source_checks = []
    for code in sorted(reused_dates):
        matches = [row for row in source_registry if row.get("code") == code]
        if len(matches) != 1:
            reused_source_checks.append({
                "source_code": code, "registry_match_count": len(matches),
                "sha256_verified": False, "status": "missing_or_ambiguous_registry_record",
            })
            continue
        row = matches[0]
        archive = root / _normal(row.get("file_path"))
        expected_sha = _normal(row.get("sha256"))
        actual_sha = _sha256(archive) if archive.is_file() else ""
        reused_source_checks.append({
            "source_code": code,
            "document_date": row.get("document_date"),
            "file_path": row.get("file_path"),
            "expected_sha256": expected_sha,
            "actual_sha256": actual_sha,
            "sha256_verified": bool(expected_sha and actual_sha == expected_sha),
            "status": (
                "verified" if expected_sha and actual_sha == expected_sha
                else "sha256_recorded_archive_not_local" if expected_sha and not archive.is_file()
                else "archive_or_hash_unverified"
            ),
        })

    master_fingerprints = {}
    for kind, relative in MASTER_PATHS.items():
        path = root / relative
        master_fingerprints[relative] = {
            "sha256": _sha256(path), "git_blob_sha": _blob_sha(path)
        }

    return {
        "status": "review_required" if any(key != "already_correct" for key in counts) else "pass",
        "scope": "exact rows from retained import specifications tied to the six manifest-selected current cennik source codes; not an independent OCR/printed-cell extraction",
        "current_source_codes": sorted(current_dates),
        "current_source_count": len(current_dates),
        "reused_technical_source_codes": sorted(reused_dates),
        "reused_technical_source_checks": reused_source_checks,
        "eligible_source_codes": sorted(set(current_dates) | set(reused_dates)),
        "spec_files_with_eligible_source_rows": len(fingerprints),
        "spec_fingerprints": fingerprints,
        "master_fingerprints": master_fingerprints,
        "facts_compared": len(dispositions),
        "disposition_counts": counts,
        "disposition_counts_by_kind": by_kind,
        "duplicate_spec_declarations_collapsed": duplicate_spec_declarations,
        "dispositions": dispositions,
        "master_mutations": 0,
        "pdf_operations": 0,
        "read_only": True,
    }
