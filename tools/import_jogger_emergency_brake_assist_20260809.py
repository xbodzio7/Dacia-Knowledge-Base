#!/usr/bin/env python3
"""Import the distinct AFU/EBA emergency-brake-assist feature from Jogger configurator PDFs."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import tempfile
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence

ROOT = Path(__file__).resolve().parents[1]
MASTER = ROOT / "data" / "master"
SPEC_PATH = ROOT / "data" / "imports" / "configuration_attribute_availability" / "jogger-emergency-brake-assist-20260809.json"
LEDGER_PATH = ROOT / "project" / "sources" / "dacia-pl-configurator-native-pdf-page-ledger-20260809.json"
ATTRIBUTE_PATH = MASTER / "attributes.csv"
ALIASES_PATH = MASTER / "attribute_aliases.csv"
AVAILABILITY_PATH = MASTER / "configuration_attribute_availability.csv"
SOURCE_PATH = MASTER / "sources.csv"
LINK_PATH = MASTER / "source_configurations.csv"
CONFIGURATION_PATH = MASTER / "configurations.csv"
AVAILABILITY_FIELDS = ("id", "code", "configuration_code", "attribute_code", "availability_status", "observation_date", "source_code", "notes")
ATTRIBUTE_FIELDS = ("id", "code", "category", "name", "data_type", "unit", "description", "status")
ALIAS_FIELDS = ("alias_code", "canonical_code", "status", "rationale")
CANONICAL_CODE = "emergency_brake_assist"
AUTO_BRAKING_CODE = "automatic_emergency_braking"
SOURCE_DATE = "2026-08-09"
SOURCE_PAGE = 4
AFU_PHRASE = "wspomaganie nagłego hamowania (AFU)"
AEBS_PHRASE = "AEBS07"
EXPECTED_ALIASES = {
    "afu": "Official Polish configurator abbreviation AFU (wspomaganie nagłego hamowania) denotes emergency brake assist; keep read-only to prevent a duplicate attribute.",
    "eba": "Official brochure abbreviation EBA denotes the same emergency brake-assist function; keep read-only to prevent a duplicate attribute.",
    "brake_assist": "English legacy synonym for emergency brake assist; keep read-only so new observations use the canonical code.",
}


class ImportContractError(RuntimeError):
    """Raised when the source-backed Jogger AFU/EBA import contract drifts."""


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


def text_sha256(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def load_spec() -> dict[str, Any]:
    payload = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    ensure(payload.get("version") == 1, "unsupported spec version")
    ensure(payload.get("kind") == "jogger_emergency_brake_assist_availability", "unexpected spec kind")
    ensure(payload.get("reviewed_on") == "2026-12-18", "review date differs")
    ensure(payload.get("observation_date") == SOURCE_DATE, "observation date differs")
    ensure(payload.get("source_page") == SOURCE_PAGE, "source page differs")
    ensure(payload.get("source_section") == "BEZPIECZEŃSTWO", "source section differs")
    ensure(payload.get("availability_status") == "standard", "availability status differs")
    ensure(payload.get("availability_id_start") == 11099, "availability ID start differs")
    attribute = payload.get("canonical_attribute")
    ensure(isinstance(attribute, dict), "canonical attribute is missing")
    ensure(attribute == {
        "id": 426,
        "code": CANONICAL_CODE,
        "category": "Brakes",
        "name": "Emergency brake assist",
        "data_type": "boolean",
        "unit": "",
        "description": "Assists the driver by increasing braking force during emergency braking; distinct from automatic emergency braking (AEBS/AEB).",
        "status": "active",
    }, "canonical attribute contract differs")
    aliases = payload.get("aliases")
    ensure(isinstance(aliases, list) and len(aliases) == 3, "expected three read-only aliases")
    alias_map = {item.get("alias_code"): item for item in aliases if isinstance(item, dict)}
    ensure(set(alias_map) == set(EXPECTED_ALIASES), "alias code set differs")
    for alias_code, rationale in EXPECTED_ALIASES.items():
        ensure(alias_map[alias_code] == {
            "alias_code": alias_code,
            "canonical_code": CANONICAL_CODE,
            "status": "read_legacy_only",
            "rationale": rationale,
        }, f"alias contract differs: {alias_code}")
    ensure(payload.get("distinct_from") == {
        "attribute_code": AUTO_BRAKING_CODE,
        "source_text": "aktywny system wspomagania nagłego hamowania z funkcją wykrywania pieszych, rowerzystów (AEBS07)",
        "reason": "Page 4 lists AFU and AEBS07 as separate safety features; automatic_emergency_braking remains a separate canonical attribute.",
    }, "automatic emergency-braking distinction differs")
    documents = payload.get("source_documents")
    ensure(isinstance(documents, list) and len(documents) == 22, "expected 22 Jogger configurator documents")
    configurations = [item.get("configuration_code") for item in documents if isinstance(item, dict)]
    ensure(len(set(configurations)) == 22, "configuration codes are not unique")
    ensure(all(isinstance(code, str) and code.startswith("jogger_") for code in configurations), "non-Jogger configuration in scope")
    return payload


def verify_ledger(spec: Mapping[str, Any]) -> dict[str, dict[str, Any]]:
    ledger = json.loads(LEDGER_PATH.read_text(encoding="utf-8"))
    ensure(file_sha256(LEDGER_PATH) == spec.get("source_ledger_sha256"), "retained configurator page ledger SHA-256 differs")
    ensure(ledger.get("summary", {}).get("documents") == 70, "configurator ledger document baseline differs")
    documents = {item.get("configuration_code"): item for item in ledger.get("documents", []) if isinstance(item, dict)}
    selected: dict[str, dict[str, Any]] = {}
    for expected in spec["source_documents"]:
        configuration = expected["configuration_code"]
        document = documents.get(configuration)
        ensure(document is not None, f"configuration missing from retained page ledger: {configuration}")
        ensure(document.get("source_code") == expected["source_code"], f"source code differs: {configuration}")
        ensure(document.get("file_path") == expected["source_path"], f"source path differs: {configuration}")
        ensure(document.get("sha256") == expected["source_sha256"], f"source PDF hash differs: {configuration}")
        page = next((item for item in document.get("pages_ledger", []) if item.get("page") == SOURCE_PAGE), None)
        ensure(page is not None, f"page 4 evidence missing: {configuration}")
        ensure(page.get("render_ok") is True and page.get("render_sha256") == expected["page4_render_sha256"], f"page 4 render receipt differs: {configuration}")
        ensure(page.get("text_sha256") == expected["page4_text_sha256"], f"page 4 text receipt differs: {configuration}")
        ensure(text_sha256(page.get("text", "")) == expected["page4_text_sha256"], f"page 4 text hash mismatch: {configuration}")
        ensure(AFU_PHRASE in page.get("text", ""), f"AFU statement missing: {configuration}")
        ensure(AEBS_PHRASE in page.get("text", ""), f"separate AEBS07 statement missing: {configuration}")
        selected[configuration] = document
    ensure(len(selected) == 22, "expected exactly 22 source-linked Jogger configurations")
    return selected


def verify_sources(spec: Mapping[str, Any], documents: Mapping[str, Mapping[str, Any]]) -> None:
    sources = {row["code"]: row for row in read_rows(SOURCE_PATH)}
    links = {
        (row.get("source_code", ""), row.get("configuration_code", ""), row.get("relationship", ""))
        for row in read_rows(LINK_PATH)
    }
    configurations = {row["code"]: row for row in read_rows(CONFIGURATION_PATH)}
    for item in spec["source_documents"]:
        configuration = item["configuration_code"]
        source_code = item["source_code"]
        source = sources.get(source_code)
        ensure(source is not None and source.get("status") == "active", f"active source missing: {source_code}")
        ensure(source.get("source_type") == "configuration_pdf" and source.get("publisher") == "Dacia" and source.get("market") == "PL", f"source identity differs: {source_code}")
        ensure(source.get("document_date") == SOURCE_DATE, f"source date differs: {source_code}")
        ensure(source.get("file_path") == item["source_path"] and source.get("sha256") == item["source_sha256"], f"source registry fingerprint differs: {source_code}")
        ensure((source_code, configuration, "documents") in links, f"source/configuration link missing: {configuration}")
        config = configurations.get(configuration)
        ensure(config is not None and config.get("status") == "active", f"active Jogger configuration missing: {configuration}")
        pdf_path = ROOT / item["source_path"]
        ensure(pdf_path.is_file() and file_sha256(pdf_path) == item["source_sha256"], f"source PDF SHA-256 mismatch: {configuration}")


def verify_attribute_and_aliases(spec: Mapping[str, Any]) -> None:
    attributes = {row["code"]: row for row in read_rows(ATTRIBUTE_PATH)}
    expected = spec["canonical_attribute"]
    ensure(attributes.get(CANONICAL_CODE) == {key: str(value) for key, value in expected.items()}, "canonical emergency_brake_assist attribute differs")
    automatic = attributes.get(AUTO_BRAKING_CODE)
    ensure(automatic is not None and automatic["code"] != CANONICAL_CODE, "automatic_emergency_braking must remain a distinct attribute")
    aliases = {row["alias_code"]: row for row in read_rows(ALIASES_PATH)}
    for item in spec["aliases"]:
        ensure(aliases.get(item["alias_code"]) == {key: str(value) for key, value in item.items()}, f"read-only alias differs: {item['alias_code']}")
    ensure(not any(code in attributes for code in EXPECTED_ALIASES), "an alias code has been reintroduced as a canonical attribute")


def expected_rows(spec: Mapping[str, Any]) -> list[dict[str, str]]:
    result = []
    note = "Source page 4, section BEZPIECZEŃSTWO: wspomaganie nagłego hamowania (AFU); distinct from AEBS07 active emergency braking."
    for index, item in enumerate(spec["source_documents"]):
        result.append({
            "id": str(int(spec["availability_id_start"]) + index),
            "code": f'{item["configuration_code"]}_{CANONICAL_CODE}_20260809',
            "configuration_code": str(item["configuration_code"]),
            "attribute_code": CANONICAL_CODE,
            "availability_status": "standard",
            "observation_date": SOURCE_DATE,
            "source_code": str(item["source_code"]),
            "notes": note,
        })
    ensure(len(result) == 22, "expected 22 Jogger emergency brake-assist observations")
    ensure([int(row["id"]) for row in result] == list(range(11099, 11121)), "availability ID range differs")
    ensure(len({row["code"] for row in result}) == 22, "availability codes are not unique")
    return result


def plan(expected: Sequence[Mapping[str, str]]) -> tuple[list[dict[str, str]], list[dict[str, str]]]:
    with AVAILABILITY_PATH.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        ensure(tuple(reader.fieldnames or ()) == AVAILABILITY_FIELDS, "configuration_attribute_availability.csv header differs")
        current = list(reader)
    by_code = {row["code"]: row for row in current}
    by_id = {row["id"]: row for row in current}
    identities = {(row["configuration_code"], row["attribute_code"], row["observation_date"]) for row in current}
    missing, existing = [], []
    for expected_row in expected:
        row = dict(expected_row)
        matched = by_code.get(row["code"])
        if matched is not None:
            ensure(matched == row, f'existing availability row differs: {row["code"]}')
            existing.append(row)
            continue
        ensure(row["id"] not in by_id, f'availability ID already used: {row["id"]}')
        identity = (row["configuration_code"], row["attribute_code"], row["observation_date"])
        ensure(identity not in identities, f"duplicate availability identity: {identity}")
        missing.append(row)
    return missing, existing


def apply_attribute(spec: Mapping[str, Any]) -> None:
    current = read_rows(ATTRIBUTE_PATH)
    by_code = {row["code"]: row for row in current}
    expected = {key: str(value) for key, value in spec["canonical_attribute"].items()}
    if CANONICAL_CODE in by_code:
        ensure(by_code[CANONICAL_CODE] == expected, "existing canonical attribute differs")
        return
    ensure(not any(row["id"] == expected["id"] for row in current), "attribute ID already used")
    write_rows_atomic(ATTRIBUTE_PATH, ATTRIBUTE_FIELDS, [*current, expected])


def apply_aliases(spec: Mapping[str, Any]) -> None:
    current = read_rows(ALIASES_PATH)
    by_code = {row["alias_code"]: row for row in current}
    for item in spec["aliases"]:
        expected = {key: str(value) for key, value in item.items()}
        existing = by_code.get(expected["alias_code"])
        if existing is not None:
            ensure(existing == expected, f'alias differs: {expected["alias_code"]}')
        else:
            current.append(expected)
    write_rows_atomic(ALIASES_PATH, ALIAS_FIELDS, current)


def apply_availability(expected: Sequence[Mapping[str, str]]) -> None:
    missing, _ = plan(expected)
    if missing:
        current = read_rows(AVAILABILITY_PATH)
        write_rows_atomic(AVAILABILITY_PATH, AVAILABILITY_FIELDS, [*current, *missing])


def verify_package(spec: Mapping[str, Any], expected: Sequence[Mapping[str, str]]) -> None:
    verify_attribute_and_aliases(spec)
    missing, existing = plan(expected)
    ensure(not missing and len(existing) == 22, f"package incomplete: missing={len(missing)}, existing={len(existing)}")
    imported = [
        row for row in read_rows(AVAILABILITY_PATH)
        if row["attribute_code"] == CANONICAL_CODE
        and row["observation_date"] == SOURCE_DATE
        and row["configuration_code"].startswith("jogger_")
    ]
    ensure(imported == [dict(row) for row in expected], "Jogger emergency_brake_assist source/date slice differs")
    auto_rows = [
        row for row in read_rows(AVAILABILITY_PATH)
        if row["attribute_code"] == AUTO_BRAKING_CODE
        and row["configuration_code"] in {item["configuration_code"] for item in spec["source_documents"]}
    ]
    auto_by_config = {row["configuration_code"]: row for row in auto_rows}
    ensure(len(auto_by_config) == 22, "existing AEBS07 automatic-emergency-braking coverage must remain distinct and intact")
    for item in spec["source_documents"]:
        auto = auto_by_config.get(item["configuration_code"])
        ensure(auto is not None and auto["availability_status"] == "standard", f"AEBS07 standard availability missing: {item['configuration_code']}")
        ensure(auto["source_code"] == item["source_code"] and auto["observation_date"] == SOURCE_DATE, f"AEBS07 source provenance differs: {item['configuration_code']}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--apply", action="store_true")
    mode.add_argument("--check", action="store_true")
    args = parser.parse_args()
    try:
        spec = load_spec()
        documents = verify_ledger(spec)
        verify_sources(spec, documents)
        expected = expected_rows(spec)
        if args.apply:
            apply_attribute(spec)
            apply_aliases(spec)
            apply_availability(expected)
        verify_package(spec, expected)
    except (ImportContractError, OSError, ValueError, KeyError, TypeError) as error:
        print(f"ERROR: {error}")
        return 1
    print("PASS: Jogger emergency brake assist (AFU/EBA) availability (22)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
