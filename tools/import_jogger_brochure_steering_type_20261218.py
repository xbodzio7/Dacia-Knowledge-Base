#!/usr/bin/env python3
"""Import the exact Jogger electric power-steering observation from brochure page 14."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import tempfile
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence

try:
    from configuration_lifecycle import is_available_on_source_date
except ModuleNotFoundError:  # package import in tests
    from tools.configuration_lifecycle import is_available_on_source_date

ROOT = Path(__file__).resolve().parents[1]
MASTER = ROOT / "data" / "master"
SPEC_PATH = ROOT / "data/imports/brochure_technical_values/jogger-steering-type-20251217.json"
VALUE_PATH = MASTER / "configuration_attribute_values.csv"
SOURCE_CODE = "src_pl_jogger_brochure_20251217"
SOURCE_PATH = ROOT / "PDF" / "Broszury" / "DACIA JOGGER broszura 20251217.pdf"
SOURCE_SHA = "eb4d44436c314d7e38d018af68e7475f03122a27f1e3f30e768f60432d338dd6"
VALUE_FIELDS = ("id", "code", "configuration_code", "attribute_code", "fuel_type_code", "gear_number", "value", "observation_date", "source_code", "notes")
EXPECTED_CONFIGURATIONS = [
    "jogger_essential_5seat_ecog120_manual",
    "jogger_expression_5seat_ecog120_manual",
    "jogger_extreme_5seat_ecog120_manual",
    "jogger_extreme_5seat_ecog120_automatic",
    "jogger_journey_5seat_ecog120_automatic",
    "jogger_expression_5seat_tce110_manual",
    "jogger_extreme_5seat_tce110_manual",
    "jogger_journey_5seat_tce110_manual",
    "jogger_expression_5seat_hybrid155_automatic",
    "jogger_extreme_5seat_hybrid155_automatic",
    "jogger_journey_5seat_hybrid155_automatic",
    "jogger_essential_7seat_ecog120_manual",
    "jogger_expression_7seat_ecog120_manual",
    "jogger_extreme_7seat_ecog120_manual",
    "jogger_extreme_7seat_ecog120_automatic",
    "jogger_journey_7seat_ecog120_automatic",
    "jogger_expression_7seat_tce110_manual",
    "jogger_extreme_7seat_tce110_manual",
    "jogger_journey_7seat_tce110_manual",
    "jogger_expression_7seat_hybrid155_automatic",
    "jogger_extreme_7seat_hybrid155_automatic",
    "jogger_journey_7seat_hybrid155_automatic"
]
EXPECTED_VALUE = "Elektryczne wspomaganie układu kierowniczego"
EXPECTED_INHERITANCE = [
    {"grade": "essential", "page": 14, "rule": "Base equipment list contains the steering-system statement."},
    {"grade": "expression", "page": 15, "rule": "expression = essential+."},
    {"grade": "extreme", "page": 16, "rule": "extreme = expression+."},
    {"grade": "journey", "page": 17, "rule": "journey = expression+."},
]


class ImportContractError(RuntimeError):
    """Raised when the reviewed Jogger steering import contract drifts."""


def ensure(condition: bool, message: str) -> None:
    if not condition:
        raise ImportContractError(message)


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        ensure(reader.fieldnames is not None, f"missing CSV header: {path}")
        return list(reader)


def write_rows_atomic(path: Path, fields: Sequence[str], rows: Iterable[Mapping[str, str]]) -> None:
    descriptor, temporary = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    except BaseException:
        try:
            os.unlink(temporary)
        except FileNotFoundError:
            pass
        raise


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_spec() -> dict[str, Any]:
    payload = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    ensure(payload.get("version") == 1, "unsupported spec version")
    ensure(payload.get("kind") == "jogger_steering_type_observations", "unexpected spec kind")
    ensure(payload.get("reviewed_on") == "2026-12-18", "review date differs")
    ensure(payload.get("observation_date") == "2025-12-17", "observation date differs")
    ensure(payload.get("source_code") == SOURCE_CODE, "source code differs")
    ensure(payload.get("source_page") == 14, "source page differs")
    ensure(payload.get("source_section") == "06. WERSJE WYPOSAŻENIA — GŁÓWNE ELEMENTY WYPOSAŻENIA (ESSENTIAL)", "source section differs")
    ensure(payload.get("value_id_start") == 9075, "value ID start differs")
    configurations = payload.get("configurations")
    ensure(isinstance(configurations, list) and len(configurations) == 22, "expected 22 configurations")
    ensure(len(set(configurations)) == 22 and set(configurations) == set(EXPECTED_CONFIGURATIONS), "configuration set differs")
    observations = payload.get("observations")
    ensure(isinstance(observations, list) and len(observations) == 1, "expected one canonical observation")
    item = observations[0]
    ensure(item == {"attribute_code": "steering_type", "value": EXPECTED_VALUE, "source_text": EXPECTED_VALUE}, "steering observation differs")
    ensure(payload.get("inheritance_evidence") == EXPECTED_INHERITANCE, "grade inheritance evidence differs")
    candidate_ids = payload.get("evidence_candidate_ids")
    ensure(candidate_ids == ["2404d9582fc1d8f88b170140d4d7e4a9aa00402c667d0dce10fa12c79d069d62", "d7f86285c2af9f5bb7c3cf57ac8d5f6ebf52658298eda11288e0207e21b05446"], "candidate anchors differ")
    return payload


def verify_source() -> None:
    sources = {row["code"]: row for row in read_rows(MASTER / "sources.csv")}
    source = sources.get(SOURCE_CODE)
    ensure(source is not None and source.get("status") == "active", "active Jogger brochure source missing")
    ensure(source.get("source_type") == "brochure_pdf" and source.get("publisher") == "Dacia" and source.get("market") == "PL", "source identity differs")
    ensure(source.get("document_date") == "2025-12-17", "source date differs")
    ensure(source.get("file_path") == "PDF/Broszury/DACIA JOGGER broszura 20251217.pdf", "source path differs")
    ensure(source.get("sha256") == SOURCE_SHA, "source registry hash differs")
    ensure(SOURCE_PATH.is_file() and file_sha256(SOURCE_PATH) == SOURCE_SHA, "archived brochure SHA-256 differs")


def verify_references(spec: Mapping[str, Any]) -> None:
    attributes = {row["code"]: row for row in read_rows(MASTER / "attributes.csv")}
    attribute = attributes.get("steering_type")
    ensure(attribute is not None, "canonical steering_type attribute missing")
    ensure((attribute.get("data_type"), attribute.get("unit"), attribute.get("status")) == ("string", "", "active"), "steering_type attribute contract differs")
    configurations = {row["code"]: row for row in read_rows(MASTER / "configurations.csv")}
    for code in spec["configurations"]:
        row = configurations.get(code)
        ensure(
            row is not None and is_available_on_source_date(row, "2025-12-17"),
            f"configuration was not available on the brochure date: {code}",
        )
    links = {
        (row.get("source_code", ""), row.get("configuration_code", ""), row.get("relationship", ""))
        for row in read_rows(MASTER / "source_configurations.csv")
    }
    for code in EXPECTED_CONFIGURATIONS:
        ensure((SOURCE_CODE, code, "brochure_technical_data_for") in links, f"source relationship missing: {code}")


def expected_rows(spec: Mapping[str, Any]) -> list[dict[str, str]]:
    observation = spec["observations"][0]
    result = []
    inheritance = "standard for Essential and inherited by Expression (page 15), Extreme (page 16) and Journey (page 17)"
    for index, configuration in enumerate(spec["configurations"]):
        result.append({
            "id": str(int(spec["value_id_start"]) + index),
            "code": f"{configuration}_steering_type_20251217",
            "configuration_code": str(configuration),
            "attribute_code": "steering_type",
            "fuel_type_code": "",
            "gear_number": "",
            "value": str(observation["value"]),
            "observation_date": str(spec["observation_date"]),
            "source_code": SOURCE_CODE,
            "notes": f'Source page 14, section {spec["source_section"]}: {observation["source_text"]}; {inheritance}.',
        })
    ensure(len(result) == 22, "expected 22 steering observations")
    ensure([int(row["id"]) for row in result] == list(range(9075, 9097)), "expected ID range differs")
    ensure(len({row["code"] for row in result}) == 22, "generated codes are not unique")
    return result


def plan(expected: Sequence[Mapping[str, str]]) -> tuple[list[dict[str, str]], list[dict[str, str]]]:
    with VALUE_PATH.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        ensure(tuple(reader.fieldnames or ()) == VALUE_FIELDS, "configuration_attribute_values.csv header differs")
        current = list(reader)
    by_code = {row["code"]: row for row in current}
    by_id = {row["id"]: row for row in current}
    identities = {(row["configuration_code"], row["attribute_code"], row["fuel_type_code"], row["gear_number"], row["observation_date"]) for row in current}
    missing, existing = [], []
    for expected_row in expected:
        row = dict(expected_row)
        matched = by_code.get(row["code"])
        if matched is not None:
            ensure(matched == row, f'existing row differs: {row["code"]}')
            existing.append(row)
            continue
        ensure(row["id"] not in by_id, f'ID already used: {row["id"]}')
        identity = (row["configuration_code"], row["attribute_code"], row["fuel_type_code"], row["gear_number"], row["observation_date"])
        ensure(identity not in identities, f"duplicate observation identity: {identity}")
        missing.append(row)
    return missing, existing


def apply(expected: Sequence[Mapping[str, str]]) -> None:
    missing, _ = plan(expected)
    if missing:
        current = read_rows(VALUE_PATH)
        write_rows_atomic(VALUE_PATH, VALUE_FIELDS, [*current, *missing])


def verify_package(expected: Sequence[Mapping[str, str]]) -> None:
    missing, existing = plan(expected)
    ensure(not missing and len(existing) == 22, f"package incomplete: missing={len(missing)}, existing={len(existing)}")
    expected_configurations = {row["configuration_code"] for row in expected}
    imported = [
        row for row in read_rows(VALUE_PATH)
        if row["source_code"] == SOURCE_CODE
        and row["attribute_code"] == "steering_type"
        and row["observation_date"] == "2025-12-17"
        and row["configuration_code"] in expected_configurations
    ]
    ensure(imported == [dict(row) for row in expected], "Jogger steering_type source/date/configuration slice differs")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--apply", action="store_true")
    mode.add_argument("--check", action="store_true")
    args = parser.parse_args()
    try:
        spec = load_spec()
        verify_source()
        verify_references(spec)
        expected = expected_rows(spec)
        if args.apply:
            apply(expected)
        verify_package(expected)
    except (ImportContractError, OSError, ValueError, KeyError, TypeError) as error:
        print(f"ERROR: {error}")
        return 1
    print("PASS: Jogger electric power-steering observations (22)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
