#!/usr/bin/env python3
"""Read-only identity and linkage preflight for the six current Polish MY26 cenniks."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = Path("data/source_intake/official_cennik_source_priority_20261215.json")
SOURCES = Path("data/master/sources.csv")
SOURCE_CONFIGURATIONS = Path("data/master/source_configurations.csv")
CONFIGURATIONS = Path("data/master/configurations.csv")


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def validate(root: Path = ROOT) -> dict[str, Any]:
    errors: list[str] = []
    manifest_path = root / MANIFEST
    sources_path = root / SOURCES
    links_path = root / SOURCE_CONFIGURATIONS
    configurations_path = root / CONFIGURATIONS

    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        sources = _read_csv(sources_path)
        links = _read_csv(links_path)
        configurations = _read_csv(configurations_path)
    except (OSError, json.JSONDecodeError, csv.Error) as exc:
        return {"status": "blocked_input_error", "errors": [str(exc)], "current_sources": []}

    current = manifest.get("current_sources")
    historical = manifest.get("historical_sources")
    if not isinstance(current, list) or len(current) != 6:
        errors.append("manifest must declare exactly six current sources")
        current = current if isinstance(current, list) else []
    if not isinstance(historical, list):
        errors.append("manifest historical_sources must be a list")
        historical = []

    declared_current_codes = {item.get("source_code") for item in current if isinstance(item, dict)}
    source_rows: dict[str, list[dict[str, str]]] = {}
    for row in sources:
        source_rows.setdefault(row.get("code", ""), []).append(row)
    configuration_codes = {row.get("code", "") for row in configurations}
    linked_pairs: set[tuple[str, str]] = set()
    links_by_source: dict[str, list[str]] = {}
    for row in links:
        source_code = row.get("source_code", "")
        configuration_code = row.get("configuration_code", "")
        pair = (source_code, configuration_code)
        if source_code in declared_current_codes:
            if pair in linked_pairs:
                errors.append(f"duplicate source/configuration link: {source_code} / {configuration_code}")
            linked_pairs.add(pair)
            links_by_source.setdefault(source_code, []).append(configuration_code)
            if configuration_code not in configuration_codes:
                errors.append(f"source link references unknown configuration: {source_code} / {configuration_code}")

    current_codes: set[str] = set()
    current_models: set[str] = set()
    verified: list[dict[str, Any]] = []
    for item in current:
        if not isinstance(item, dict):
            errors.append("current source entry must be an object")
            continue
        code = item.get("source_code")
        model = item.get("model")
        if not isinstance(code, str) or not code:
            errors.append("current source entry has no source_code")
            continue
        if code in current_codes:
            errors.append(f"duplicate current source code: {code}")
        current_codes.add(code)
        if not isinstance(model, str) or not model:
            errors.append(f"{code}: missing model family")
        elif model in current_models:
            errors.append(f"duplicate current model family: {model}")
        else:
            current_models.add(model)
        matches = source_rows.get(code, [])
        if len(matches) != 1:
            errors.append(f"{code}: expected exactly one source registry row, found {len(matches)}")
            continue
        row = matches[0]
        expected = {
            "market": item.get("market"),
            "document_date": item.get("document_date"),
            "file_path": item.get("repository_path"),
            "sha256": item.get("sha256"),
            "status": "active",
        }
        for field, value in expected.items():
            if row.get(field, "") != value:
                errors.append(f"{code}: registry mismatch for {field}")
        if item.get("temporal_role") != "current":
            errors.append(f"{code}: current source temporal_role is not current")
        relative = item.get("repository_path")
        if not isinstance(relative, str) or not relative:
            errors.append(f"{code}: missing repository_path")
            continue
        source_path = (root / relative).resolve()
        if not source_path.is_relative_to(root.resolve()):
            errors.append(f"{code}: source path escapes repository root")
            continue
        if not source_path.is_file():
            errors.append(f"{code}: archived source file is missing")
            continue
        digest = hashlib.sha256(source_path.read_bytes()).hexdigest()
        if digest != item.get("sha256"):
            errors.append(f"{code}: archived source SHA-256 mismatch")
        linked = links_by_source.get(code, [])
        if not linked:
            errors.append(f"{code}: no source-to-configuration links")
        verified.append({
            "model": model,
            "source_code": code,
            "document_date": item.get("document_date"),
            "archive_sha256_verified": digest == item.get("sha256"),
            "configuration_links": len(linked),
        })

    historical_codes: set[str] = set()
    for item in historical:
        if not isinstance(item, dict):
            errors.append("historical source entry must be an object")
            continue
        code = item.get("source_code")
        if not isinstance(code, str) or not code:
            errors.append("historical source entry has no source_code")
            continue
        if code in historical_codes or code in current_codes:
            errors.append(f"duplicate or conflicting temporal source role: {code}")
        historical_codes.add(code)
        if len(source_rows.get(code, [])) != 1:
            errors.append(f"{code}: historical source registry row missing or duplicated")
        if item.get("temporal_role") != "historical":
            errors.append(f"{code}: historical temporal_role is not historical")
        if item.get("non_blocking") is not True:
            errors.append(f"{code}: historical source must be explicitly non-blocking")
        if item.get("superseded_by") not in current_codes:
            errors.append(f"{code}: superseded_by must reference a current source code")

    result = {
        "status": "pass" if not errors else "fail",
        "current_source_count": len(verified),
        "historical_source_count": len(historical_codes),
        "verified_current_sources": verified,
        "errors": errors,
        "scope_boundary": [
            "Checks manifest-to-registry identity and actual archived-byte SHA-256.",
            "Checks source-to-configuration link integrity and temporal-role separation.",
            "Does not count PDF pages, interpret PDF cells, reconcile master prices/equipment/technical facts, or authorize imports.",
        ],
    }
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="emit machine-readable JSON")
    args = parser.parse_args()
    result = validate()
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print("Official Polish MY26 cennik current-source preflight: " + result["status"].upper())
        print(f"Current sources: {result.get('current_source_count', 0)}; historical sources: {result.get('historical_source_count', 0)}")
        for error in result.get("errors", []):
            print("ERROR: " + error)
        for boundary in result.get("scope_boundary", []):
            print("SCOPE: " + boundary)
    return 0 if result["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
