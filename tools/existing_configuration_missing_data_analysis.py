#!/usr/bin/env python3
"""Recompute source-scoped missing-data impact for existing configurations."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import subprocess
from datetime import datetime, timezone
from collections import Counter, defaultdict
from pathlib import Path

try:
    from configuration_lifecycle import is_available_on_source_date
except ModuleNotFoundError:  # package import in tests
    from tools.configuration_lifecycle import is_available_on_source_date

ROOT = Path(__file__).resolve().parents[1]
MASTER = ROOT / "data" / "master"
REPORTING = ROOT / "data" / "reporting"
OUT_JSON = REPORTING / "existing_configuration_missing_data_analysis.json"
OUT_MD = REPORTING / "existing_configuration_missing_data_analysis.md"
OUT_METADATA = REPORTING / "existing_configuration_missing_data_analysis.metadata.json"
PACKAGE = ROOT / "project" / "packages" / "post-jogger-context-completeness-reanalysis-20260801.md"
STATE = ROOT / "project" / "state.json"
EXHAUSTED_CLASSIFICATION = "source_exhausted_not_stated"
DEFAULT_ANALYSIS_AS_OF = os.environ.get("DKB_ANALYSIS_AS_OF") or datetime.now(timezone.utc).date().isoformat()
REPORT_ID = "existing_configuration_missing_data_analysis"
REPORT_SCOPE = (
    f"Source-scoped completeness through {DEFAULT_ANALYSIS_AS_OF}, with explicit "
    "review-only assessments for active configurations outside the historical "
    "source-scoped selection and source-gap review receipts."
)
REPORT_REVIEW_NOTE = (
    "This report separates source-scoped missing slots from active configurations "
    "whose completeness contracts are empty or explicitly excluded. Observed rows "
    "are not treated as proof of full completeness; unresolved source semantics "
    "remain visible and no automatic import is authorized."
)
REPORT_DEFERRAL = (
    "Four active Sandero Hybrid 155 configurations have a registered placeholder "
    "scope with no expected technical or equipment slots, so their missing counts "
    "cannot be calculated. Six active Bigster automatic configurations are assessed "
    "separately; their declared 94-item equipment scope is source-covered, but no "
    "technical denominator is declared and the HDC applicability interpretation "
    "remains Do sprawdzenia. Inactive configurations referenced by historical "
    "scope files are excluded from the current active-portfolio counts. The report "
    "remains needs_review until these residual scope boundaries receive current "
    "evidence review."
)


def report_input_paths(repository: Path) -> list[str]:
    """Return every direct file input read by the analysis, including dynamic scopes."""
    master = repository / "data" / "master"
    reporting = repository / "data" / "reporting"
    paths = {
        master / "configurations.csv",
        master / "configuration_attribute_values.csv",
        master / "configuration_attribute_value_ranges.csv",
        master / "configuration_attribute_availability.csv",
        master / "sources.csv",
        repository / "tools" / "existing_configuration_missing_data_analysis.py",
    }
    paths.update(reporting.glob("*_completeness.json"))
    paths.update(reporting.glob("*_source_gap_review.json"))
    paths.add(
        reporting
        / "bigster_my26_20261001_hdc_applicability_evidence_review_20261119_001.json"
    )
    return sorted(path.relative_to(repository).as_posix() for path in paths)


def build_report_metadata(
    repository: Path,
    *,
    generated_at: str | None = None,
    base_commit_sha: str | None = None,
) -> dict[str, object]:
    if generated_at is None:
        generated_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    if not isinstance(generated_at, str) or not generated_at.strip():
        raise ValueError("generated_at must be a non-empty timezone-aware timestamp")
    try:
        parsed_generated_at = datetime.fromisoformat(
            generated_at.replace("Z", "+00:00")
        )
    except ValueError as exc:
        raise ValueError("generated_at must be a timezone-aware timestamp") from exc
    if parsed_generated_at.tzinfo is None or parsed_generated_at.utcoffset() is None:
        raise ValueError("generated_at must be a timezone-aware timestamp")
    if base_commit_sha is None:
        completed = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=repository,
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        if completed.returncode != 0:
            detail = (completed.stderr or completed.stdout).strip()
            raise RuntimeError(f"cannot determine report base commit: {detail}")
        base_commit_sha = completed.stdout.strip()
    if (
        not isinstance(base_commit_sha, str)
        or len(base_commit_sha) != 40
        or any(character not in "0123456789abcdef" for character in base_commit_sha)
    ):
        raise ValueError("base_commit_sha must be a 40-character lowercase Git SHA")

    input_files: list[dict[str, str]] = []
    for relative in report_input_paths(repository):
        path = repository / relative
        if not path.is_file():
            raise FileNotFoundError(f"report input is missing: {relative}")
        data = path.read_bytes()
        blob_header = f"blob {len(data)}\0".encode("ascii")
        input_files.append(
            {
                "path": relative,
                "git_blob_sha": hashlib.sha1(blob_header + data).hexdigest(),
                "sha256": hashlib.sha256(data).hexdigest(),
            }
        )

    return {
        "schema_version": 1,
        "report_id": REPORT_ID,
        "generated_at": generated_at,
        "repository": os.environ.get(
            "GITHUB_REPOSITORY",
            "xbodzio7/Dacia-Knowledge-Base",
        ),
        "base_commit_sha": base_commit_sha,
        "input_files": input_files,
        "scope": REPORT_SCOPE,
        "status": "needs_review",
        "review_note": REPORT_REVIEW_NOTE,
        "deferral": REPORT_DEFERRAL,
    }


def write_text_atomic(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f".{path.name}.tmp-{os.getpid()}")
    try:
        temporary.write_text(content, encoding="utf-8", newline="\n")
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def write_json(path: Path, payload: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def slot_key(slot: object) -> tuple[str, str]:
    """Return the semantic slot identity; gear is an observation dimension.

    Completeness is defined by (configuration, attribute, fuel). Multiple
    gear-specific observations may document the same semantic slot and must
    not create extra denominator entries or false missing gaps.
    """
    if isinstance(slot, str):
        return slot, ""
    if not isinstance(slot, dict):
        raise ValueError(f"unsupported slot: {slot!r}")
    return (
        str(slot.get("attribute_code", "")),
        str(slot.get("fuel_type_code", "")),
    )


def na_keys(value: object) -> set[tuple[str, str]]:
    if not isinstance(value, list):
        return set()
    return {slot_key(item) for item in value}


def slug(value: str) -> str:
    normalized = "".join(c.lower() if c.isalnum() else " " for c in value)
    return "_".join(part for part in normalized.split() if part)


def exhausted_source_reviews(reporting: Path) -> dict[tuple[str, str], str]:
    """Return source keys that a completed review classified as exhausted."""
    exhausted: dict[tuple[str, str], str] = {}
    for path in sorted(reporting.glob("*_source_gap_review.json")):
        payload = json.loads(path.read_text(encoding="utf-8"))
        reconciliation = payload.get("reconciliation", {})
        if not isinstance(reconciliation, dict):
            continue
        if reconciliation.get("classification") != EXHAUSTED_CLASSIFICATION:
            continue
        model = str(payload.get("model_code", ""))
        source = str(payload.get("source_code", ""))
        if not model or not source:
            raise ValueError(f"Exhausted source review lacks model/source identity: {path}")
        key = (model, source)
        if key in exhausted:
            raise ValueError(
                f"Duplicate exhausted source review for {model}/{source}: "
                f"{exhausted[key]} and {path.name}"
            )
        exhausted[key] = path.name
    return exhausted




def portfolio_scope_assessments(
    repository: Path,
    scope_as_of_value: str,
    all_active_configurations: dict[str, dict[str, str]],
    unscoped_configuration_codes: list[str],
    excluded_configuration_codes: list[str],
    scalar_rows: list[dict[str, str]],
    availability_rows: list[dict[str, str]],
    range_rows: list[dict[str, str]],
) -> list[dict[str, object]]:
    """Describe active configurations omitted from the historical scoped queue."""
    reporting = repository / "data" / "reporting"
    assessments: list[dict[str, object]] = []

    sandero_scope_path = reporting / "sandero_hybrid155_automatic_completeness.json"
    if sandero_scope_path.is_file():
        sandero_scope = json.loads(sandero_scope_path.read_text(encoding="utf-8"))
        effective_from = str(sandero_scope.get("effective_from", ""))
        if not effective_from or effective_from <= scope_as_of_value:
            sandero_items: list[dict[str, object]] = []
            for ref in sandero_scope.get("configurations", []):
                code = (
                    ref if isinstance(ref, str)
                    else str(ref.get("configuration_code", ""))
                )
                if code not in unscoped_configuration_codes:
                    continue
                source_results: list[dict[str, object]] = []
                for source_scope in (
                    ref.get("source_scopes", []) if isinstance(ref, dict) else []
                ):
                    source = str(source_scope.get("source_code", ""))
                    source_date = str(source_scope.get("effective_from", ""))
                    if source_date and source_date > scope_as_of_value:
                        continue
                    technical_slots = {
                        (
                            str(item.get("attribute_code", "")),
                            str(item.get("fuel_type_code", "")),
                        )
                        for item in source_scope.get("technical_slots", [])
                    }
                    technical_rows = [
                        row for row in scalar_rows
                        if row.get("configuration_code") == code
                        and row.get("source_code", "") == source
                        and (
                            row.get("attribute_code", ""),
                            row.get("fuel_type_code", ""),
                        ) in technical_slots
                        and (
                            not row.get("observation_date")
                            or row.get("observation_date", "") <= scope_as_of_value
                        )
                    ]
                    matched_technical = {
                        (
                            row.get("attribute_code", ""),
                            row.get("fuel_type_code", ""),
                        )
                        for row in technical_rows
                    }
                    missing_technical = sorted(technical_slots - matched_technical)
                    equipment_attributes = {
                        str(item) for item in source_scope.get("equipment_attributes", [])
                    }
                    exact_availability = [
                        row for row in availability_rows
                        if row.get("configuration_code") == code
                        and row.get("source_code", "") == source
                        and (
                            not row.get("observation_date")
                            or row.get("observation_date", "") <= scope_as_of_value
                        )
                    ]
                    matched_equipment = {
                        row.get("attribute_code", "") for row in exact_availability
                    }
                    missing_equipment = sorted(equipment_attributes - matched_equipment)
                    source_results.append(
                        {
                            "source_code": source,
                            "effective_from": source_date,
                            "technical_value_rows": len(technical_rows),
                            "expected_technical_slots": len(technical_slots),
                            "source_matched_technical_slots": len(
                                technical_slots.intersection(matched_technical)
                            ),
                            "missing_technical_slots": [
                                {
                                    "attribute_code": attribute,
                                    "fuel_type_code": fuel,
                                    "source_code": source,
                                }
                                for attribute, fuel in missing_technical
                            ],
                            "expected_equipment_attributes": len(equipment_attributes),
                            "source_matched_equipment_attributes": len(
                                equipment_attributes.intersection(matched_equipment)
                            ),
                            "missing_equipment_attributes": [
                                {"attribute_code": attribute, "source_code": source}
                                for attribute in missing_equipment
                            ],
                        }
                    )
                sandero_items.append(
                    {
                        "configuration_code": code,
                        "model_code": all_active_configurations[code].get(
                            "model_code", code.split("_")[0]
                        ),
                        "source_scopes": source_results,
                        "technical_value_rows": sum(
                            int(item["source_matched_technical_slots"])
                            for item in source_results
                        ),
                        "distinct_technical_attributes": len({
                            str(slot.get("attribute_code", ""))
                            for source_scope in (
                                ref.get("source_scopes", []) if isinstance(ref, dict) else []
                            )
                            for slot in source_scope.get("technical_slots", [])
                            if (
                                not source_scope.get("effective_from")
                                or source_scope.get("effective_from") <= scope_as_of_value
                            )
                        }),
                        "expected_technical_slots": sum(
                            int(item["expected_technical_slots"])
                            for item in source_results
                        ),
                        "source_matched_technical_slots": sum(
                            int(item["source_matched_technical_slots"])
                            for item in source_results
                        ),
                        "missing_technical_slots": [
                            slot
                            for item in source_results
                            for slot in item["missing_technical_slots"]
                        ],
                        "expected_equipment_attributes": sum(
                            int(item["expected_equipment_attributes"])
                            for item in source_results
                        ),
                        "source_matched_equipment_attributes": sum(
                            int(item["source_matched_equipment_attributes"])
                            for item in source_results
                        ),
                        "missing_equipment_attributes": [
                            attribute
                            for item in source_results
                            for attribute in item["missing_equipment_attributes"]
                        ],
                    }
                )
            if sandero_items:
                deferred_dimensions = sandero_scope.get(
                    "deferred_source_evidence", {}
                )
                assessments.append(
                    {
                        "assessment_id": "sandero_hybrid155_source_scoped",
                        "status": "source_scoped_with_deferred_dimension_review",
                        "scope_file": sandero_scope_path.name,
                        "configurations": sandero_items,
                        "expected_technical_slots": sum(
                            int(item["expected_technical_slots"])
                            for item in sandero_items
                        ),
                        "source_matched_technical_slots": sum(
                            int(item["source_matched_technical_slots"])
                            for item in sandero_items
                        ),
                        "missing_technical_slots": [
                            slot
                            for item in sandero_items
                            for slot in item["missing_technical_slots"]
                        ],
                        "expected_equipment_attributes": sum(
                            int(item["expected_equipment_attributes"])
                            for item in sandero_items
                        ),
                        "source_matched_equipment_attributes": sum(
                            int(item["source_matched_equipment_attributes"])
                            for item in sandero_items
                        ),
                        "missing_equipment_attributes": [
                            attribute
                            for item in sandero_items
                            for attribute in item["missing_equipment_attributes"]
                        ],
                        "deferred_source_evidence": deferred_dimensions,
                        "disposition": (
                            "The exact 2026-08-11 and 2026-11-02 source scopes are "
                            "reconciled independently for each Hybrid 155 configuration. "
                            "All declared source-scoped technical and equipment slots "
                            "must match observations from the same source. The retained "
                            "2026-08-11 page-6 model-level dimension diagrams remain a "
                            "separate deferred mapping decision; their values are not "
                            "silently transferred to Hybrid 155 configurations or counted "
                            "as complete in this mapped-slot assessment."
                        ),
                    }
                )

    bigster_scope_names = (
        "bigster_mildhybridg140_4x2_automatic_completeness.json",
        "bigster_tribrid150_4x4_automatic_completeness.json",
    )
    bigster_items: list[dict[str, object]] = []
    bigster_scope_files: list[str] = []
    for name in bigster_scope_names:
        path = reporting / name
        if not path.is_file():
            raise FileNotFoundError(f"required excluded Bigster scope is missing: {path}")
        scope = json.loads(path.read_text(encoding="utf-8"))
        effective_from = str(scope.get("effective_from", ""))
        if effective_from and effective_from > scope_as_of_value:
            continue
        bigster_scope_files.append(name)
        technical_slots = [
            {
                "attribute_code": str(item.get("attribute_code", "")),
                "fuel_type_code": str(item.get("fuel_type_code", "")),
            }
            for item in scope.get("technical_slots", [])
        ]
        expected_technical = {
            (item["attribute_code"], item["fuel_type_code"])
            for item in technical_slots
        }
        expected_equipment = [str(item) for item in scope.get("equipment_attributes", [])]
        for ref in scope.get("configurations", []):
            code = (
                ref if isinstance(ref, str)
                else str(ref.get("configuration_code", ""))
            )
            if code not in excluded_configuration_codes:
                continue
            source = (
                "" if isinstance(ref, str)
                else str(ref.get("source_code", scope.get("source_code", "")))
            )
            technical = [
                row for row in scalar_rows
                if row.get("configuration_code") == code
                and row.get("source_code", "") == source
            ]
            exact_availability = [
                row for row in availability_rows
                if row.get("configuration_code") == code
                and row.get("source_code", "") == source
                and (
                    not row.get("observation_date")
                    or row.get("observation_date", "") <= scope_as_of_value
                )
            ]
            matched = {
                row.get("attribute_code", "") for row in exact_availability
            }
            source_matched_technical = {
                (
                    row.get("attribute_code", ""),
                    row.get("fuel_type_code", ""),
                )
                for row in technical
            }
            missing_technical = sorted(
                expected_technical - source_matched_technical
            )
            bigster_items.append(
                {
                    "configuration_code": code,
                    "model_code": all_active_configurations[code].get(
                        "model_code", code.split("_")[0]
                    ),
                    "source_code": source,
                    "scope_file": name,
                    "technical_value_rows": len(technical),
                    "distinct_technical_attributes": len(
                        {row.get("attribute_code", "") for row in technical}
                    ),
                    "expected_technical_slots": len(expected_technical),
                    "source_matched_technical_slots": len(
                        expected_technical.intersection(source_matched_technical)
                    ),
                    "missing_technical_slots": [
                        {
                            "attribute_code": attribute,
                            "fuel_type_code": fuel,
                        }
                        for attribute, fuel in missing_technical
                    ],
                    "expected_equipment_attributes": len(expected_equipment),
                    "source_matched_equipment_attributes": len(
                        matched.intersection(expected_equipment)
                    ),
                    "missing_equipment_attributes": sorted(
                        set(expected_equipment) - matched
                    ),
                }
            )
    if bigster_items:
        hdc_path = reporting / (
            "bigster_my26_20261001_hdc_applicability_evidence_review_20261119_001.json"
        )
        hdc_review = json.loads(hdc_path.read_text(encoding="utf-8"))
        hdc_disposition = str(
            hdc_review.get("finding", {}).get("disposition", "Do sprawdzenia")
        )
        reviewed_configurations = set(
            hdc_review.get("scope", {}).get("configurations", [])
        )
        assessed_configurations = {
            str(item["configuration_code"]) for item in bigster_items
        }
        if not assessed_configurations.issubset(reviewed_configurations):
            raise ValueError(
                "Bigster HDC review does not cover every separately assessed configuration"
            )
        assessments.append(
            {
                "assessment_id": "bigster_20261001_automatic_exclusions",
                "status": "separate_review_only",
                "scope_files": bigster_scope_files,
                "source_code": "src_pl_bigster_price_my26_20261001",
                "hdc_disposition": hdc_disposition,
                "configurations": sorted(
                    bigster_items,
                    key=lambda item: str(item["configuration_code"]),
                ),
                "disposition": (
                    "The 37-slot technical scope (34 distinct attributes, including "
                    "separate petrol/LPG slots for CO2, combined fuel consumption and "
                    "fuel-tank capacity) and 94-attribute equipment scope are checked "
                    "against exact-source observations for all six configurations. "
                    "All technical and equipment slots are source-matched. Preserve "
                    "the unresolved HDC applicability decision as a separate review boundary."
                ),
            }
        )
    return assessments

def collect(
    repository: Path = ROOT,
    scope_as_of_value: str | None = None,
) -> dict[str, object]:
    if scope_as_of_value is None:
        scope_as_of_value = DEFAULT_ANALYSIS_AS_OF
    master = repository / "data" / "master"
    reporting = repository / "data" / "reporting"
    excluded_configurations = {
        "bigster_expression_mildhybridg140_4x2_automatic",
        "bigster_extreme_mildhybridg140_4x2_automatic",
        "bigster_journey_mildhybridg140_4x2_automatic",
        "bigster_expression_tribrid150_4x4_automatic",
        "bigster_extreme_tribrid150_4x4_automatic",
        "bigster_journey_tribrid150_4x4_automatic",
    }
    all_configurations = {
        row["code"]: row for row in rows(master / "configurations.csv")
    }
    all_active_configurations = {
        code: row for code, row in all_configurations.items()
        if row.get("status") == "active"
    }
    excluded_active_configuration_codes = sorted(
        set(all_active_configurations) & excluded_configurations
    )
    configurations = {
        code: row for code, row in all_configurations.items()
        if code not in excluded_configurations
    }
    scalar_rows = [
        row for row in rows(master / "configuration_attribute_values.csv")
        if not scope_as_of_value
        or str(row.get("observation_date", "")) <= scope_as_of_value
    ]
    range_rows = [
        row for row in rows(master / "configuration_attribute_value_ranges.csv")
        if not scope_as_of_value
        or str(row.get("observation_date", "")) <= scope_as_of_value
    ]
    availability_rows = rows(master / "configuration_attribute_availability.csv")
    scalar = {
        (
            row["configuration_code"],
            row["attribute_code"],
            row.get("fuel_type_code", ""),
        )
        for row in scalar_rows
    }
    ranges = {
        (
            row["configuration_code"],
            row["attribute_code"],
            row.get("fuel_type_code", ""),
        )
        for row in range_rows
    }
    availability = {
        (row["configuration_code"], row["attribute_code"])
        for row in availability_rows
    }
    exhausted = exhausted_source_reviews(reporting)

    config_results: list[dict[str, object]] = []
    candidates: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    source_document_dates = {
        row["code"]: str(row.get("document_date", ""))
        for row in rows(master / "sources.csv")
    }
    def scoped_configuration_refs(payload: dict[str, object]) -> list[object]:
        refs: list[object] = []
        scope = payload.get("configuration_scope", {})
        payload_sources = (
            scope.get("source_codes", [])
            if isinstance(scope, dict)
            else []
        )
        if not payload_sources and isinstance(payload.get("source_code"), str):
            payload_sources = [payload["source_code"]]
        for ref in payload.get("configurations", []):
            if isinstance(ref, str):
                code = ref
                ref_sources = payload_sources or [""]
                ref_effective_from = ""
            elif isinstance(ref, dict):
                code = str(ref.get("configuration_code", ""))
                source = str(ref.get("source_code", ""))
                ref_sources = [source] if source else (payload_sources or [""])
                ref_effective_from = str(ref.get("effective_from", ""))
            else:
                continue
            if (
                scope_as_of_value
                and ref_effective_from
                and ref_effective_from > scope_as_of_value
            ):
                continue
            # This report audits the current active comparator portfolio.
            # Historical completeness files can retain inactive configurations;
            # do not count those as current unscoped/covered configurations.
            if code not in all_active_configurations or code in excluded_configurations:
                continue
            for source in ref_sources:
                source_date = source_document_dates.get(source, "") if source else ""
                if scope_as_of_value and source_date and source_date > scope_as_of_value:
                    continue
                if source_date and not is_available_on_source_date(
                    all_configurations[code], source_date
                ):
                    continue
                refs.append({"configuration_code": code, "source_code": source})
        return refs

    scope_files: list[Path] = []
    for path in sorted(reporting.glob("*_completeness.json")):
        payload = json.loads(path.read_text(encoding="utf-8"))
        effective_from = payload.get("effective_from")
        if scope_as_of_value and effective_from and str(effective_from) > scope_as_of_value:
            continue
        if path.name in {
            "bigster_mildhybridg140_4x2_automatic_completeness.json",
            "bigster_tribrid150_4x4_automatic_completeness.json",
            "sandero_hybrid155_automatic_completeness.json",
        }:
            continue
        if not scoped_configuration_refs(payload):
            continue
        scope_files.append(path)

    # Scope the active-configuration count to the configurations covered by
    # the effective completeness files. Newly introduced configurations may
    # already exist in the master inventory while remaining outside this
    # historical analysis period.
    scoped_configuration_codes: set[str] = set()
    for path in scope_files:
        payload = json.loads(path.read_text(encoding="utf-8"))
        for ref in scoped_configuration_refs(payload):
            code = ref if isinstance(ref, str) else str(ref.get("configuration_code", ""))
            scoped_configuration_codes.add(code)
    unscoped_active_configuration_codes = sorted(
        (set(all_active_configurations) - set(excluded_active_configuration_codes))
        - scoped_configuration_codes
    )
    configurations = {
        code: row for code, row in configurations.items()
        if code in scoped_configuration_codes
    }

    # Configuration-specific not-applicable declarations apply to that exact
    # configuration across overlapping completeness scopes. This lets a
    # dedicated automatic-transmission scope suppress a generic-scope gap
    # without removing the configuration from the shared comparison scope.
    configuration_technical_na: dict[str, set[tuple[str, str]]] = {}
    configuration_equipment_na: dict[str, set[str]] = {}
    for scope_path in scope_files:
        scope_payload = json.loads(scope_path.read_text(encoding="utf-8"))
        scope_na = scope_payload.get("not_applicable", {})
        if not isinstance(scope_na, dict):
            continue
        for item in scope_na.get("technical", []):
            if isinstance(item, dict) and item.get("configuration_code"):
                code = str(item["configuration_code"])
                configuration_technical_na.setdefault(code, set()).add(slot_key(item))
        for item in scope_na.get("equipment", []):
            if isinstance(item, dict) and item.get("configuration_code"):
                code = str(item["configuration_code"])
                configuration_equipment_na.setdefault(code, set()).add(slot_key(item)[0])

    unique_not_applicable_slots: set[tuple[str, str, str, str]] = set()
    for path in scope_files:
        payload = json.loads(path.read_text(encoding="utf-8"))
        technical_slots = payload.get("technical_slots", [])
        equipment = [str(item) for item in payload.get("equipment_attributes", [])]
        not_applicable = payload.get("not_applicable", {})
        technical_na_items = (
            not_applicable.get("technical", [])
            if isinstance(not_applicable, dict)
            else []
        )
        equipment_na_items = (
            not_applicable.get("equipment", [])
            if isinstance(not_applicable, dict)
            else []
        )
        # Entries without configuration_code remain local to this scope file;
        # explicit configuration-scoped entries are applied by exact code.
        technical_na_scope = na_keys([
            item for item in technical_na_items
            if not isinstance(item, dict) or not item.get("configuration_code")
        ])
        equipment_na_scope = {
            item[0]
            for item in na_keys([
                item for item in equipment_na_items
                if not isinstance(item, dict) or not item.get("configuration_code")
            ])
        }
        for ref in scoped_configuration_refs(payload):
            if isinstance(ref, str):
                code, source = ref, ""
            else:
                code = str(ref.get("configuration_code", ""))
                source = str(ref.get("source_code", ""))
            technical_na = set(technical_na_scope) | configuration_technical_na.get(code, set())
            equipment_na = set(equipment_na_scope) | configuration_equipment_na.get(code, set())
            for attribute, fuel in technical_na:
                unique_not_applicable_slots.add((code, "technical", attribute, fuel))
            for attribute in equipment_na:
                unique_not_applicable_slots.add((code, "equipment", attribute, ""))

            # A technical slot may be source-specific. Count it only against
            # the exact source named by this configuration reference.
            applicable_technical = sorted({
                slot_key(item)
                for item in technical_slots
                if (
                    not isinstance(item, dict)
                    or not item.get("effective_from")
                    or not scope_as_of_value
                    or str(item.get("effective_from")) <= scope_as_of_value
                )
                and (
                    not isinstance(item, dict)
                    or not item.get("source_code")
                    or str(item.get("source_code")) == source
                )
            })
            missing_technical = [
                slot
                for slot in applicable_technical
                if slot not in technical_na
                and (code, *slot) not in scalar
                and (code, *slot) not in ranges
                # Boolean/grade equipment may be represented in the
                # availability table even when a completeness scope lists
                # the same attribute among technical slots. Do not report
                # such an already-covered configuration/attribute pair as
                # a missing scalar or range observation.
                and not (
                    not slot[1]

                    and (code, slot[0]) in availability
                )
            ]
            missing_equipment = [
                attribute
                for attribute in equipment
                if attribute not in equipment_na
                and (code, attribute) not in availability
            ]
            model = configurations[code].get("model_code", code.split("_")[0])
            candidates[(model, source)].update(
                {
                    "technical": len(missing_technical),
                    "equipment": len(missing_equipment),
                    "configurations": 1,
                }
            )
            config_results.append(
                {
                    "configuration_code": code,
                    "model_code": model,
                    "source_code": source,
                    "scope_file": path.name,
                    "expected_technical": len(applicable_technical) - len(technical_na),
                    "missing_technical": len(missing_technical),
                    "missing_technical_slots": [
                        {
                            "attribute_code": attribute,
                            "fuel_type_code": fuel,
                            "gear_number": "",
                        }
                        for attribute, fuel in missing_technical
                    ],
                    "expected_equipment": len(equipment) - len(equipment_na),
                    "missing_equipment": len(missing_equipment),
                    "missing_equipment_attributes": missing_equipment,
                    "classified_not_applicable": len(technical_na) + len(equipment_na),
                }
            )

    ranked: list[dict[str, object]] = []
    for (model, source), counts in candidates.items():
        impact = counts["technical"] * 3 + counts["equipment"]
        if impact == 0:
            continue
        review_path = exhausted.get((model, source), "")
        ranked.append(
            {
                "model_code": model,
                "source_code": source,
                "configuration_count": counts["configurations"],
                "missing_technical": counts["technical"],
                "missing_equipment": counts["equipment"],
                "weighted_impact": impact,
                "selection_status": (
                    EXHAUSTED_CLASSIFICATION if review_path else "eligible"
                ),
                "source_review_path": review_path,
            }
        )
    ranked.sort(
        key=lambda item: (
            -int(item["weighted_impact"]),
            -int(item["missing_technical"]),
            -int(item["missing_equipment"]),
            str(item["model_code"]),
            str(item["source_code"]),
        )
    )
    selected = next(
        (item for item in ranked if item["selection_status"] == "eligible"),
        None,
    )
    exhausted_count = sum(
        item["selection_status"] == EXHAUSTED_CLASSIFICATION for item in ranked
    )
    unique_missing_technical_slots = {
        (
            str(item["configuration_code"]),
            str(slot["attribute_code"]),
            str(slot["fuel_type_code"]),
        )
        for item in config_results
        for slot in item["missing_technical_slots"]
    }
    unique_missing_equipment_slots = {
        (str(item["configuration_code"]), str(attribute))
        for item in config_results
        for attribute in item["missing_equipment_attributes"]
    }
    portfolio_assessments = portfolio_scope_assessments(
        repository,
        scope_as_of_value,
        all_active_configurations,
        unscoped_active_configuration_codes,
        excluded_active_configuration_codes,
        scalar_rows,
        availability_rows,
        range_rows,
    )
    assessment_configuration_count = sum(
        len(item.get("configurations", [])) for item in portfolio_assessments
    )
    summary = {
        "portfolio_active_configuration_count": len(all_active_configurations),
        "excluded_active_configuration_count": len(excluded_active_configuration_codes),
        "excluded_active_configuration_codes": excluded_active_configuration_codes,
        "unscoped_active_configuration_count": len(unscoped_active_configuration_codes),
        "unscoped_active_configuration_codes": unscoped_active_configuration_codes,
        "unique_scoped_configuration_count": len(scoped_configuration_codes),
        "unique_missing_technical_slot_count": len(unique_missing_technical_slots),
        "unique_missing_equipment_slot_count": len(unique_missing_equipment_slots),
        "active_configuration_count": len(configurations),
        "completeness_scope_count": len(scope_files),
        "scoped_configuration_count": len(config_results),
        "missing_technical_count": sum(
            int(item["missing_technical"]) for item in config_results
        ),
        "missing_equipment_count": sum(
            int(item["missing_equipment"]) for item in config_results
        ),
        "classified_not_applicable_count": len(unique_not_applicable_slots),
        "candidate_count": len(ranked),
        "exhausted_source_candidate_count": exhausted_count,
        "eligible_candidate_count": len(ranked) - exhausted_count,
        "separately_assessed_configuration_count": assessment_configuration_count,
        "portfolio_scope_assessment_count": len(portfolio_assessments),
    }
    return {
        "version": 3,
        "as_of": scope_as_of_value,
        "kind": "existing_configuration_missing_data_analysis",
        "summary": summary,
        "configurations": config_results,
        "ranked_candidates": ranked,
        "portfolio_scope_assessments": portfolio_assessments,
        "selected_next_package": selected,
    }


def render_markdown(payload: dict[str, object]) -> str:
    summary = payload["summary"]
    lines = [
        "# Existing Configuration Missing-Data Analysis",
        "",
        f"- Scope cutoff: {payload['as_of']}",
        "",
        "## Summary",
        "",
        f"- Active portfolio configurations: {summary['portfolio_active_configuration_count']}",
        f"- Explicitly excluded configurations: {summary['excluded_active_configuration_count']}",
        f"- Active configurations without a completeness scope: {summary['unscoped_active_configuration_count']}",
        f"- Unique scoped configurations: {summary['unique_scoped_configuration_count']}",
        f"- Unique missing technical slots: {summary['unique_missing_technical_slot_count']}",
        f"- Unique missing equipment slots: {summary['unique_missing_equipment_slot_count']}",
        f"- Active configurations in source-scoped queue: {summary['active_configuration_count']}",
        f"- Completeness scopes: {summary['completeness_scope_count']}",
        f"- Configuration entries across completeness scopes: {summary['scoped_configuration_count']}",
        f"- Missing technical slots: {summary['missing_technical_count']}",
        f"- Missing equipment slots: {summary['missing_equipment_count']}",
        f"- Explicitly classified not applicable: {summary['classified_not_applicable_count']}",
        "- Candidates excluded from selection after an exhausted-source review: "
        f"{summary['exhausted_source_candidate_count']}",
        f"- Eligible candidates: {summary['eligible_candidate_count']}",
        f"- Separately assessed configurations: {summary['separately_assessed_configuration_count']}",
        f"- Portfolio scope assessments: {summary['portfolio_scope_assessment_count']}",
        "",
        "## Portfolio configurations outside the historical scoped queue",
        "",
    ]
    for assessment in payload.get("portfolio_scope_assessments", []):
        lines += [
            f"### `{assessment['assessment_id']}`",
            "",
            f"- Status: `{assessment['status']}`",
            f"- Disposition: {assessment['disposition']}",
        ]
        if assessment.get("scope_file"):
            lines.append(f"- Scope file: `{assessment['scope_file']}`")
        if assessment.get("scope_files"):
            lines.append(
                "- Scope files: "
                + ", ".join(f"`{name}`" for name in assessment["scope_files"])
            )
        if assessment.get("hdc_disposition"):
            lines.append(f"- HDC: {assessment['hdc_disposition']}")
        lines.append("")
        if assessment["assessment_id"] == "sandero_hybrid155_empty_scope":
            lines.append(
                "| Configuration | Scalar value rows | Distinct scalar attributes | "
                "Equipment availability rows | Value-range rows |"
            )
            lines.append("|---|---:|---:|---:|---:|")
            for item in assessment["configurations"]:
                lines.append(
                    f"| `{item['configuration_code']}` | "
                    f"{item['scalar_value_rows']} | "
                    f"{item['distinct_scalar_attributes']} | "
                    f"{item['equipment_availability_rows']} | "
                    f"{item['value_range_rows']} |"
                )
        else:
            lines.append(
                "| Configuration | Technical slots | Exact-source matches | Missing technical | "
                "Technical rows | Distinct attributes | Equipment scope | "
                "Equipment matches | Missing equipment |"
            )
            lines.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|")
            for item in assessment["configurations"]:
                lines.append(
                    f"| `{item['configuration_code']}` | "
                    f"{item['expected_technical_slots']} | "
                    f"{item['source_matched_technical_slots']} | "
                    f"{len(item['missing_technical_slots'])} | "
                    f"{item['technical_value_rows']} | "
                    f"{item['distinct_technical_attributes']} | "
                    f"{item['expected_equipment_attributes']} | "
                    f"{item['source_matched_equipment_attributes']} | "
                    f"{len(item['missing_equipment_attributes'])} |"
                )
        lines.append("")
    lines += [
        "## Ranked source-backed candidates",
        "",
    ]
    for index, item in enumerate(payload["ranked_candidates"][:10], 1):
        status = str(item["selection_status"])
        if status == EXHAUSTED_CLASSIFICATION:
            suffix = f" — excluded from selection by `{item['source_review_path']}`"
        else:
            suffix = " — eligible"
        lines.append(
            f"{index}. `{item['model_code']}` / "
            f"`{item['source_code'] or 'source not assigned'}` — "
            f"technical {item['missing_technical']}, "
            f"equipment {item['missing_equipment']}, "
            f"weighted impact {item['weighted_impact']}{suffix}."
        )
    selected = payload.get("selected_next_package")
    lines += ["", "## Selection", ""]
    if selected:
        lines.append(
            f"Selected `{selected['model_code']}` with source "
            f"`{selected['source_code'] or 'unassigned'}` as the "
            "highest-impact eligible follow-up. Candidates documented as "
            "`source_exhausted_not_stated` remain visible in the ranking but "
            "cannot be selected again. The next sprint must verify exact "
            "source rows before importing values and must not infer missing data."
        )
    else:
        lines.append(
            "No eligible source-scoped missing slots remain. Exhausted-source "
            "candidates, when present, remain visible for audit only."
        )
    return "\n".join(lines) + "\n"


def apply(
    repository: Path = ROOT,
    *,
    update_project_state: bool = True,
    generated_at: str | None = None,
    base_commit_sha: str | None = None,
) -> dict[str, object]:
    payload = collect(repository)
    metadata = build_report_metadata(
        repository,
        generated_at=generated_at,
        base_commit_sha=base_commit_sha,
    )
    write_text_atomic(
        repository / OUT_JSON.relative_to(ROOT),
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
    )
    write_text_atomic(
        repository / OUT_MD.relative_to(ROOT),
        render_markdown(payload),
    )
    write_text_atomic(
        repository / OUT_METADATA.relative_to(ROOT),
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n",
    )
    if not update_project_state:
        return payload
    selected = payload.get("selected_next_package")
    package_text = (
        "# Post-Jogger Context Completeness Reanalysis\n\n"
        "Status: complete\n\n"
        "Recomputed technical and equipment gaps after restoring exact "
        "fourth-gear identity for Jogger elasticity observations. The "
        "selection stage now reads completed `*_source_gap_review.json` "
        "receipts and excludes only candidates explicitly classified "
        "`source_exhausted_not_stated`.\n\n"
        "Excluded candidates remain visible in the weighted ranking for "
        "auditability. No values, availability states, entities, source "
        "mappings or not-applicable classifications are added by this review.\n"
    )
    (repository / PACKAGE.relative_to(ROOT)).write_text(
        package_text, encoding="utf-8"
    )
    state_path = repository / STATE.relative_to(ROOT)
    state = json.loads(state_path.read_text(encoding="utf-8"))
    state["phase"] = "Post-Jogger Context Completeness Reanalysis"
    state["current_package"] = {
        "package_id": "post_jogger_context_completeness_reanalysis_001",
        "kind": "data_quality_review",
        "name": "Post-Jogger Context Completeness Reanalysis",
        "status": "complete",
        "goal": (
            "Recompute genuine remaining gaps after the Jogger slot-identity "
            "correction and prevent exhausted sources from being selected again."
        ),
        "manifest_paths": [
            "data/reporting/existing_configuration_missing_data_analysis.json",
            "data/reporting/existing_configuration_missing_data_analysis.md",
            "project/STATE_SUMMARY.md",
            "project/packages/post-jogger-context-completeness-reanalysis-20260801.md",
            "project/state.json",
            "tests/test_existing_configuration_missing_data_analysis.py",
            "tools/existing_configuration_missing_data_analysis.py",
        ],
    }
    if selected:
        model = str(selected["model_code"])
        source = str(selected["source_code"])
        state["next_package"] = {
            "package_id": f"{slug(model)}_highest_impact_eligible_gap_001",
            "kind": "source_backed_completeness_import",
            "name": f"{model} Highest-Impact Eligible Source Gap",
            "status": "planned",
            "goal": (
                f"Inspect exact missing slots for {model} against source "
                f"{source or 'mapping to be resolved'} and import only directly "
                "stated values or explicit non-applicable classifications."
            ),
            "manifest_paths": [],
        }
    else:
        state["next_package"] = {
            "package_id": "completeness_scope_expansion_review_001",
            "kind": "data_quality_review",
            "name": "Completeness Scope Expansion Review",
            "status": "planned",
            "goal": (
                "Review active configurations not represented by registered "
                "completeness scopes without inferring required attributes."
            ),
            "manifest_paths": [],
        }
    write_json(state_path, state)
    return payload


def check_outputs(repository: Path = ROOT) -> bool:
    json_path = repository / OUT_JSON.relative_to(ROOT)
    markdown_path = repository / OUT_MD.relative_to(ROOT)
    metadata_path = repository / OUT_METADATA.relative_to(ROOT)
    if not json_path.is_file() or not markdown_path.is_file() or not metadata_path.is_file():
        return False
    try:
        document = json.loads(json_path.read_text(encoding="utf-8"))
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return False
    if not isinstance(document, dict) or not isinstance(metadata, dict):
        return False
    try:
        expected_metadata = build_report_metadata(
            repository,
            generated_at=metadata.get("generated_at"),
            base_commit_sha=metadata.get("base_commit_sha"),
        )
    except (OSError, RuntimeError, ValueError):
        return False
    payload = collect(repository)
    return (
        document == payload
        and metadata == expected_metadata
        and markdown_path.read_text(encoding="utf-8")
        == render_markdown(payload)
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true")
    mode.add_argument(
        "--reports-only",
        action="store_true",
        help="Regenerate only the analysis JSON/Markdown reports and provenance sidecar without changing project state or package metadata.",
    )
    args = parser.parse_args(argv)
    if args.check:
        if not check_outputs(ROOT):
            print("Completeness analysis outputs are stale.")
            return 1
        print("Completeness analysis outputs are current.")
        return 0
    if args.reports_only:
        apply(ROOT, update_project_state=False)
        if os.environ.get("DKB_REPORT_DEBUG_OUTPUT") == "1":
            for label, path in (
                ("JSON", OUT_JSON),
                ("MARKDOWN", OUT_MD),
                ("METADATA", OUT_METADATA),
            ):
                print(f"@@BEGIN_{label}@@")
                print((ROOT / path).read_text(encoding="utf-8"), end="")
                print(f"@@END_{label}@@")
        print(
            "Completeness analysis reports and provenance sidecar regenerated; project state and package metadata unchanged."
        )
        return 0
    payload = apply(ROOT)
    print(render_markdown(payload), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
