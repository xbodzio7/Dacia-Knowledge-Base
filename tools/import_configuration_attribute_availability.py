#!/usr/bin/env python3
"""Plan, apply and verify source-backed Polish cennik equipment availability."""
from __future__ import annotations

import argparse
import json
import re
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Any

try:
    from import_configuration_values import (
        ImportSpecError, _compact_text, _file_sha256, _registered_source_path,
        _write_csv_atomic, extract_page_candidates, read_csv,
    )
except ModuleNotFoundError:
    from tools.import_configuration_values import (
        ImportSpecError, _compact_text, _file_sha256, _registered_source_path,
        _write_csv_atomic, extract_page_candidates, read_csv,
    )

SPEC_VERSION = 1
SPEC_KIND = "configuration_attribute_availability"
MASTER_RELATIVE = Path("data/master/configuration_attribute_availability.csv")
FIELDS = ("id", "code", "configuration_code", "attribute_code", "availability_status",
          "observation_date", "source_code", "notes")
TOP_LEVEL_KEYS = {"version", "kind", "id_start", "observation_date", "source_page",
                  "source_section", "notes_template", "rows"}
ROW_REQUIRED = {"configuration_code", "attribute_code", "availability_status",
                "source_code", "source_text"}
ROW_OPTIONAL = {"notes"}
VALID_STATUSES = frozenset({"standard", "optional", "not_available", "unknown", "package"})


@dataclass(frozen=True)
class AvailabilityRow:
    configuration_code: str
    attribute_code: str
    availability_status: str
    source_code: str
    source_text: str
    notes: str


@dataclass(frozen=True)
class AvailabilitySpec:
    path: Path
    id_start: int
    observation_date: str
    source_page: int
    source_section: str
    notes_template: str
    rows: tuple[AvailabilityRow, ...]


@dataclass(frozen=True)
class AvailabilityPlan:
    expected_rows: tuple[dict[str, str], ...]
    existing_rows: tuple[dict[str, str], ...]
    missing_rows: tuple[dict[str, str], ...]


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise ImportSpecError(message)


def _iso(value: Any, label: str) -> str:
    _require(isinstance(value, str), f"{label} must be a string")
    try:
        parsed = date.fromisoformat(value)
    except ValueError as exc:
        raise ImportSpecError(f"{label} must be an ISO date") from exc
    _require(parsed.isoformat() == value, f"{label} must use YYYY-MM-DD")
    return value


def load_spec(path: Path) -> AvailabilitySpec:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ImportSpecError(f"cannot read availability spec: {exc}") from exc
    _require(isinstance(payload, dict) and set(payload) == TOP_LEVEL_KEYS,
             "availability spec has missing or unknown top-level keys")
    _require(payload["version"] == SPEC_VERSION and payload["kind"] == SPEC_KIND,
             "unsupported availability spec version or kind")
    _require(type(payload["id_start"]) is int and payload["id_start"] > 0,
             "id_start must be a positive integer")
    observation_date = _iso(payload["observation_date"], "observation_date")
    _require(type(payload["source_page"]) is int and payload["source_page"] > 0,
             "source_page must be a positive integer")
    section, template = payload["source_section"], payload["notes_template"]
    _require(isinstance(section, str) and section.strip(), "source_section is required")
    placeholders_allowed = {"page", "source_text", "configuration_code", "attribute_code",
                             "availability_status", "observation_date"}
    placeholders = set(re.findall(r"{([a-z_]+)}", template)) if isinstance(template, str) else set()
    _require(isinstance(template, str) and "{page}" in template and "{source_text}" in template,
             "notes_template must contain {page} and {source_text}")
    _require(placeholders <= placeholders_allowed, "notes_template contains unsupported placeholders")
    rows_payload = payload["rows"]
    _require(isinstance(rows_payload, list) and bool(rows_payload), "rows must be non-empty")
    rows: list[AvailabilityRow] = []
    seen: set[tuple[str, str, str]] = set()
    for i, item in enumerate(rows_payload, 1):
        label = f"rows[{i}]"
        _require(isinstance(item, dict) and ROW_REQUIRED <= set(item) <= ROW_REQUIRED | ROW_OPTIONAL,
                 f"{label} has missing or unknown keys")
        values = {key: item[key] for key in ROW_REQUIRED}
        notes = item.get("notes", "")
        for key, value in values.items():
            _require(isinstance(value, str) and value.strip(), f"{label}.{key} must be a non-empty string")
        _require(isinstance(notes, str), f"{label}.notes must be a string")
        _require(values["availability_status"] in VALID_STATUSES,
                 f"{label}.availability_status is not an approved canonical status")
        key = (values["configuration_code"], values["attribute_code"], values["source_code"])
        _require(key not in seen, f"{label} duplicates configuration/attribute/source")
        seen.add(key)
        rows.append(AvailabilityRow(**values, notes=notes))
    return AvailabilitySpec(path.resolve(), payload["id_start"], observation_date,
                            payload["source_page"], section, template, tuple(rows))


def _verify_source_evidence(repository: Path, spec: AvailabilitySpec) -> None:
    _, sources = read_csv(repository / "data/master/sources.csv")
    sources_by_code = {row["code"]: row for row in sources}
    try:
        priority = json.loads((repository / "data/source_intake/official_cennik_source_priority_20261215.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ImportSpecError(f"cannot read current cennik priority registry: {exc}") from exc
    current_sources = {
        row["source_code"]: row for row in priority.get("current_sources", [])
        if isinstance(row, dict) and row.get("temporal_role") == "current"
    }
    page_cache: dict[Path, list[tuple[str, str]]] = {}
    for row in spec.rows:
        source = sources_by_code.get(row.source_code)
        _require(source is not None, f"unknown source {row.source_code!r}")
        _require(source.get("market") == "PL", "availability importer accepts Polish cennik sources only")
        _require(source.get("source_type") == "configuration_pdf",
                 "availability importer accepts registered configuration_pdf cennik sources only")
        current = current_sources.get(row.source_code)
        _require(current is not None, f"source {row.source_code} is not in the current cennik priority registry")
        _require(source.get("document_date") == current.get("document_date"),
                 f"source date differs from current cennik priority registry: {row.source_code}")
        _require(source.get("file_path") == current.get("repository_path"),
                 f"source path differs from current cennik priority registry: {row.source_code}")
        _require(source.get("sha256") == current.get("sha256"),
                 f"source SHA-256 differs from current cennik priority registry: {row.source_code}")
        _require(source.get("market") == current.get("market", "PL") == "PL",
                 f"source market differs from current cennik priority registry: {row.source_code}")
        _require(source.get("status") == "active", "registered cennik source is not active")
        source_path = _registered_source_path(repository, source)
        expected_hash = source.get("sha256", "")
        _require(re.fullmatch(r"[0-9a-f]{64}", expected_hash) is not None,
                 f"source has no valid SHA-256: {row.source_code}")
        _require(_file_sha256(source_path) == expected_hash,
                 f"registered source hash mismatch: {row.source_code}")
        _require(spec.observation_date >= source.get("document_date", ""),
                 f"observation date predates source document: {row.source_code}")
        if source_path not in page_cache:
            page_cache[source_path] = extract_page_candidates(source_path, spec.source_page)
        section, source_text = _compact_text(spec.source_section), _compact_text(row.source_text)
        _require(any(section in _compact_text(text) and source_text in _compact_text(text)
                     for _, text in page_cache[source_path]),
                 f"page {spec.source_page} does not contain declared availability evidence for {row.configuration_code}/{row.attribute_code}")


def plan_import(repository: Path, spec: AvailabilitySpec) -> AvailabilityPlan:
    _verify_source_evidence(repository, spec)
    fields, current = read_csv(repository / MASTER_RELATIVE)
    _require(tuple(fields) == FIELDS, "configuration_attribute_availability.csv header differs from canonical contract")
    _, configurations = read_csv(repository / "data/master/configurations.csv")
    _, attributes = read_csv(repository / "data/master/attributes.csv")
    _, statuses = read_csv(repository / "data/master/enums/equipment_availability_statuses.csv")
    _, source_configurations = read_csv(repository / "data/master/source_configurations.csv")
    configs = {row["code"] for row in configurations if row.get("status") == "active"}
    attrs = {row["code"] for row in attributes if row.get("status") == "active"}
    active_statuses = {row["code"] for row in statuses if row.get("status") == "active"}
    source_pairs = {(row["source_code"], row["configuration_code"]) for row in source_configurations}
    ids = [int(row["id"]) for row in current]
    _require(len(ids) == len(set(ids)) and all(value > 0 for value in ids),
             "existing availability IDs must be unique positive integers")
    expected: list[dict[str, str]] = []
    seen_keys: set[tuple[str, str, str, str]] = set()
    for index, row in enumerate(spec.rows):
        _require(row.configuration_code in configs, f"unknown or inactive configuration {row.configuration_code!r}")
        _require(row.attribute_code in attrs, f"unknown or inactive attribute {row.attribute_code!r}")
        _require(row.availability_status in active_statuses,
                 f"inactive availability status {row.availability_status!r}")
        _require((row.source_code, row.configuration_code) in source_pairs,
                 f"source does not document configuration {row.configuration_code!r}")
        key = (row.configuration_code, row.attribute_code, spec.observation_date, row.source_code)
        _require(key not in seen_keys, "duplicate natural key in availability spec")
        seen_keys.add(key)
        code = f"{row.configuration_code}_{row.attribute_code}_{spec.observation_date.replace('-', '')}"
        notes = spec.notes_template.format(
            page=spec.source_page, source_text=row.source_text,
            configuration_code=row.configuration_code, attribute_code=row.attribute_code,
            availability_status=row.availability_status, observation_date=spec.observation_date,
        )
        _require(notes.strip(), "generated availability notes must not be empty")
        if row.notes:
            notes = f"{notes} {row.notes}".strip()
        expected.append({
            "id": str(spec.id_start + index), "code": code,
            "configuration_code": row.configuration_code, "attribute_code": row.attribute_code,
            "availability_status": row.availability_status, "observation_date": spec.observation_date,
            "source_code": row.source_code, "notes": notes,
        })
    by_id = {row["id"]: row for row in current}
    by_code = {row["code"]: row for row in current}
    by_natural = {(r["configuration_code"], r["attribute_code"], r["observation_date"], r["source_code"]): r
                  for r in current}
    existing: list[dict[str, str]] = []
    missing: list[dict[str, str]] = []
    for row in expected:
        natural = (row["configuration_code"], row["attribute_code"], row["observation_date"], row["source_code"])
        candidates = [candidate for candidate in (by_id.get(row["id"]), by_code.get(row["code"]), by_natural.get(natural))
                      if candidate is not None]
        if not candidates:
            missing.append(row)
        else:
            _require(all(candidate == row for candidate in candidates),
                     f"existing availability row conflicts with spec: {row['code']}")
            existing.append(row)
    if missing:
        max_id = max(ids, default=0)
        _require(int(missing[0]["id"]) > max_id, "missing availability IDs must exceed current maximum ID")
        _require([int(row["id"]) for row in missing] ==
                 list(range(int(missing[0]["id"]), int(missing[0]["id"]) + len(missing))),
                 "missing availability IDs must form a contiguous suffix")
    return AvailabilityPlan(tuple(expected), tuple(existing), tuple(missing))


def apply_import(repository: Path, spec: AvailabilitySpec) -> AvailabilityPlan:
    plan = plan_import(repository, spec)
    if plan.missing_rows:
        path = repository / MASTER_RELATIVE
        fields, current = read_csv(path)
        _write_csv_atomic(path, fields, [*current, *plan.missing_rows])
    return verify_import(repository, spec)


def verify_import(repository: Path, spec: AvailabilitySpec) -> AvailabilityPlan:
    plan = plan_import(repository, spec)
    _require(not plan.missing_rows, f"{len(plan.missing_rows)} availability rows are missing")
    return plan


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spec", type=Path, required=True)
    parser.add_argument("--repository", type=Path, default=Path(__file__).resolve().parents[1])
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--apply", action="store_true")
    modes.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    try:
        spec_path = args.spec if args.spec.is_absolute() else args.repository / args.spec
        spec = load_spec(spec_path)
        plan = apply_import(args.repository, spec) if args.apply else (
            verify_import(args.repository, spec) if args.verify else plan_import(args.repository, spec))
    except (ImportSpecError, OSError, ValueError, KeyError) as exc:
        parser.error(str(exc))
    print(json.dumps({"kind": SPEC_KIND, "rows": len(plan.expected_rows),
                      "existing": len(plan.existing_rows), "missing": len(plan.missing_rows),
                      "mode": "apply" if args.apply else "verify" if args.verify else "plan"}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
