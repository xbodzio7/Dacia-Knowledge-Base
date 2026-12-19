#!/usr/bin/env python3
"""Plan, apply and verify source-backed Polish catalogue-price observations."""
from __future__ import annotations

import argparse
import csv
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
SPEC_KIND = "configuration_prices"
MASTER_RELATIVE = Path("data/master/configuration_prices.csv")
FIELDS = ("id", "code", "configuration_code", "market", "price_type", "amount",
          "currency_code", "price_date", "source_code", "notes")
TOP_LEVEL_KEYS = {"version", "kind", "id_start", "observation_date", "source_page",
                  "source_section", "notes_template", "rows"}
ROW_REQUIRED = {"configuration_code", "source_code", "amount", "price_date", "source_text"}
ROW_OPTIONAL = {"notes"}
PRICE_CODE_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{2,159}$")
AMOUNT_RE = re.compile(r"^[1-9][0-9]*$")


@dataclass(frozen=True)
class PriceRow:
    configuration_code: str
    source_code: str
    amount: str
    price_date: str
    source_text: str
    notes: str


@dataclass(frozen=True)
class PriceSpec:
    path: Path
    id_start: int
    observation_date: str
    source_page: int
    source_section: str
    notes_template: str
    rows: tuple[PriceRow, ...]


@dataclass(frozen=True)
class PricePlan:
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


def load_spec(path: Path) -> PriceSpec:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ImportSpecError(f"cannot read price spec: {exc}") from exc
    _require(isinstance(payload, dict) and set(payload) == TOP_LEVEL_KEYS,
             "price spec has missing or unknown top-level keys")
    _require(payload["version"] == SPEC_VERSION and payload["kind"] == SPEC_KIND,
             "unsupported price spec version or kind")
    _require(type(payload["id_start"]) is int and payload["id_start"] > 0,
             "id_start must be a positive integer")
    observation_date = _iso(payload["observation_date"], "observation_date")
    _require(type(payload["source_page"]) is int and payload["source_page"] > 0,
             "source_page must be a positive integer")
    section = payload["source_section"]
    template = payload["notes_template"]
    _require(isinstance(section, str) and section.strip(), "source_section is required")
    allowed_placeholders = {"page", "source_text", "configuration_code", "amount", "price_date", "observation_date"}
    placeholders = set(re.findall(r"{([a-z_]+)}", template)) if isinstance(template, str) else set()
    _require(isinstance(template, str) and "{page}" in template and "{source_text}" in template,
             "notes_template must contain {page} and {source_text}")
    _require(placeholders <= allowed_placeholders, "notes_template contains unsupported placeholders")
    rows_payload = payload["rows"]
    _require(isinstance(rows_payload, list) and rows_payload, "rows must be non-empty")
    rows: list[PriceRow] = []
    seen: set[tuple[str, str]] = set()
    for i, item in enumerate(rows_payload, 1):
        label = f"rows[{i}]"
        _require(isinstance(item, dict) and ROW_REQUIRED <= set(item) <= ROW_REQUIRED | ROW_OPTIONAL,
                 f"{label} has missing or unknown keys")
        config = item["configuration_code"]
        source = item["source_code"]
        amount = item["amount"]
        source_text = item["source_text"]
        notes = item.get("notes", "")
        for value, name in ((config, "configuration_code"), (source, "source_code"),
                            (source_text, "source_text"), (notes, "notes")):
            _require(isinstance(value, str) and (name == "notes" or value.strip()),
                     f"{label}.{name} must be a string")
        _require(isinstance(amount, str) and AMOUNT_RE.fullmatch(amount) is not None,
                 f"{label}.amount must be a canonical positive integer in PLN")
        key = (config, source)
        _require(key not in seen, f"{label} duplicates configuration/source")
        seen.add(key)
        rows.append(PriceRow(config, source, amount, _iso(item["price_date"], f"{label}.price_date"),
                             source_text, notes))
    return PriceSpec(path.resolve(), payload["id_start"], observation_date,
                     payload["source_page"], section, template, tuple(rows))


def _verify_source_evidence(repository: Path, spec: PriceSpec) -> None:
    _, sources = read_csv(repository / "data/master/sources.csv")
    by_code = {row["code"]: row for row in sources}
    page_cache: dict[Path, list[tuple[str, str]]] = {}
    for row in spec.rows:
        source = by_code.get(row.source_code)
        _require(source is not None, f"unknown source {row.source_code!r}")
        _require(source.get("market") == "PL", "configuration-price importer accepts Polish cennik sources only")
        _require(source.get("source_type") in {"price_list", "catalogue_price_list", "configuration_pdf"},
                 "registered source type is not an approved cennik type")
        source_path = _registered_source_path(repository, source)
        expected_hash = source.get("sha256", "")
        _require(re.fullmatch(r"[0-9a-f]{64}", expected_hash) is not None,
                 f"source has no valid SHA-256: {row.source_code}")
        _require(_file_sha256(source_path) == expected_hash, f"registered source hash mismatch: {row.source_code}")
        if source_path not in page_cache:
            page_cache[source_path] = extract_page_candidates(source_path, spec.source_page)
        section = _compact_text(spec.source_section)
        source_text = _compact_text(row.source_text)
        _require(any(section in _compact_text(text) and source_text in _compact_text(text)
                     for _, text in page_cache[source_path]),
                 f"page {spec.source_page} does not contain declared price evidence for {row.configuration_code}")
        _require(row.price_date >= source.get("document_date", ""), "price_date predates source document")


def plan_import(repository: Path, spec: PriceSpec) -> PricePlan:
    _verify_source_evidence(repository, spec)
    fields, current = read_csv(repository / MASTER_RELATIVE)
    _require(tuple(fields) == FIELDS, "configuration_prices.csv header differs from canonical contract")
    _, configurations = read_csv(repository / "data/master/configurations.csv")
    config_codes = {row["code"] for row in configurations}
    _, sources = read_csv(repository / "data/master/sources.csv")
    sources_by_code = {row["code"]: row for row in sources}
    ids = [int(row["id"]) for row in current]
    _require(len(ids) == len(set(ids)) and all(value > 0 for value in ids),
             "existing price IDs must be unique positive integers")
    expected: list[dict[str, str]] = []
    natural_keys: set[tuple[str, str, str, str, str]] = set()
    for index, row in enumerate(spec.rows):
        _require(row.configuration_code in config_codes,
                 f"unknown configuration {row.configuration_code!r}")
        source = sources_by_code[row.source_code]
        _require(row.price_date >= source.get("document_date", ""),
                 f"price date predates source: {row.source_code}")
        key = (row.configuration_code, "PL", "catalog_gross", row.price_date, row.source_code)
        _require(key not in natural_keys, "duplicate natural key in price spec")
        natural_keys.add(key)
        code = f"{row.configuration_code}_pl_catalog_gross_{row.price_date.replace('-', '')}"
        _require(PRICE_CODE_RE.fullmatch(code) is not None, f"generated price code is invalid: {code}")
        notes = "Reviewed {0}; ".format(spec.observation_date) + spec.notes_template.format(
            page=spec.source_page, source_text=row.source_text,
            configuration_code=row.configuration_code, amount=row.amount,
            price_date=row.price_date, observation_date=spec.observation_date,
        )
        if row.notes:
            notes = f"{notes} {row.notes}".strip()
        expected.append({
            "id": str(spec.id_start + index), "code": code,
            "configuration_code": row.configuration_code, "market": "PL",
            "price_type": "catalog_gross", "amount": row.amount, "currency_code": "PLN",
            "price_date": row.price_date, "source_code": row.source_code, "notes": notes,
        })
    by_code = {row["code"]: row for row in current}
    by_natural = {(r["configuration_code"], r["market"], r["price_type"], r["price_date"], r["source_code"]): r
                  for r in current}
    existing: list[dict[str, str]] = []
    missing: list[dict[str, str]] = []
    for row in expected:
        actual = by_code.get(row["code"]) or by_natural.get(
            (row["configuration_code"], row["market"], row["price_type"], row["price_date"], row["source_code"]))
        if actual is None:
            missing.append(row)
        else:
            _require(actual == row, f"conflicting existing catalogue price row: {row['code']}")
            existing.append(actual)
    if missing:
        max_id = max(ids, default=0)
        for row in missing:
            _require(int(row["id"]) > max_id, "missing price IDs must exceed the current maximum ID")
    return PricePlan(tuple(expected), tuple(existing), tuple(missing))


def apply_import(repository: Path, spec: PriceSpec) -> PricePlan:
    plan = plan_import(repository, spec)
    if plan.missing_rows:
        path = repository / MASTER_RELATIVE
        fields, current = read_csv(path)
        _write_csv_atomic(path, fields, [*current, *plan.missing_rows])
    return verify_import(repository, spec)


def verify_import(repository: Path, spec: PriceSpec) -> PricePlan:
    plan = plan_import(repository, spec)
    _require(not plan.missing_rows, f"{len(plan.missing_rows)} catalogue price rows are missing")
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
