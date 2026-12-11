#!/usr/bin/env python3
"""Recompute source-scoped missing-data impact for existing configurations."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import subprocess
from datetime import datetime, timezone
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MASTER = ROOT / "data" / "master"
REPORTING = ROOT / "data" / "reporting"
OUT_JSON = REPORTING / "existing_configuration_missing_data_analysis.json"
OUT_MD = REPORTING / "existing_configuration_missing_data_analysis.md"
OUT_METADATA = REPORTING / "existing_configuration_missing_data_analysis.metadata.json"
PACKAGE = ROOT / "project" / "packages" / "post-jogger-context-completeness-reanalysis-20260801.md"
STATE = ROOT / "project" / "state.json"
EXHAUSTED_CLASSIFICATION = "source_exhausted_not_stated"
DEFAULT_ANALYSIS_AS_OF = datetime.now(timezone.utc).date().isoformat()
REPORT_ID = "existing_configuration_missing_data_analysis"
REPORT_SCOPE = (
    f"Completeness scopes through {DEFAULT_ANALYSIS_AS_OF}; active configurations "
    "referenced by those scopes; source-gap review receipts"
)
REPORT_REVIEW_NOTE = (
    "The committed JSON/Markdown pair remains the historical 2026-08-01 snapshot. "
    "This package adds five Stepway folded-mirror width observations and extends "
    "source-scoped completeness definitions; it does not regenerate the historical "
    "gap snapshot as a current 2026-12-10 report. Do not use its missing-count totals "
    "as current portfolio totals."
)
REPORT_DEFERRAL = (
    "This report remains a historical baseline for completeness scopes through "
    "2026-07-31. The 2026-12-10 Stepway import and scope additions alter live master "
    "data but do not change this historical as-of scope. The provenance sidecar must "
    "remain needs_review until a separately reviewed current-state gap report is "
    "generated and committed as a paired JSON/Markdown package."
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


def slot_key(slot: object) -> tuple[str, str, str]:
    if isinstance(slot, str):
        return slot, "", ""
    if not isinstance(slot, dict):
        raise ValueError(f"unsupported slot: {slot!r}")
    return (
        str(slot.get("attribute_code", "")),
        str(slot.get("fuel_type_code", "")),
        str(slot.get("gear_number", "")),
    )


def na_keys(value: object) -> set[tuple[str, str, str]]:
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
    all_active_configurations = {
        row["code"]: row
        for row in rows(master / "configurations.csv")
        if row.get("status") == "active"
    }
    excluded_active_configuration_codes = sorted(
        set(all_active_configurations) & excluded_configurations
    )
    configurations = {
        code: row
        for code, row in all_active_configurations.items()
        if code not in excluded_configurations
    }
    scalar = {
        (
            row["configuration_code"],
            row["attribute_code"],
            row.get("fuel_type_code", ""),
            row.get("gear_number", ""),
        )
        for row in rows(master / "configuration_attribute_values.csv")
        if not scope_as_of_value
        or str(row.get("observation_date", "")) <= scope_as_of_value
    }
    ranges = {
        (
            row["configuration_code"],
            row["attribute_code"],
            row.get("fuel_type_code", ""),
            row.get("gear_number", ""),
        )
        for row in rows(master / "configuration_attribute_value_ranges.csv")
        if not scope_as_of_value
        or str(row.get("observation_date", "")) <= scope_as_of_value
    }
    availability = {
        (row["configuration_code"], row["attribute_code"])
        for row in rows(master / "configuration_attribute_availability.csv")
    }
    exhausted = exhausted_source_reviews(reporting)

    config_results: list[dict[str, object]] = []
    candidates: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    source_document_dates = {
        row["code"]: str(row.get("document_date", ""))
        for row in rows(master / "sources.csv")
    }
    scope_files: list[Path] = []
    for path in sorted(reporting.glob("*_completeness.json")):
        payload = json.loads(path.read_text(encoding="utf-8"))
        effective_from = payload.get("effective_from")
        if scope_as_of_value and effective_from:
            if str(effective_from) > scope_as_of_value:
                continue
        elif scope_as_of_value:
            future_sources = sorted({
                str(ref["source_code"])
                for ref in payload.get("configurations", [])
                if isinstance(ref, dict)
                and isinstance(ref.get("source_code"), str)
                and source_document_dates.get(ref["source_code"], "") > scope_as_of_value
            })
            if future_sources:
                raise ValueError(
                    f"{path.name}: effective_from is required because linked source "
                    f"document dates are later than analysis cutoff {scope_as_of_value}: "
                    + ", ".join(future_sources)
                )
        if path.name in {
            "bigster_mildhybridg140_4x2_automatic_completeness.json",
            "bigster_tribrid150_4x4_automatic_completeness.json",
            "sandero_hybrid155_automatic_completeness.json",
        }:
            continue
        scope_files.append(path)

    # Scope the active-configuration count to the configurations covered by
    # the effective completeness files. Newly introduced configurations may
    # already exist in the master inventory while remaining outside this
    # historical analysis period.
    scoped_configuration_codes: set[str] = set()
    for path in scope_files:
        payload = json.loads(path.read_text(encoding="utf-8"))
        for ref in payload.get("configurations", []):
            code = ref if isinstance(ref, str) else str(ref.get("configuration_code", ""))
            if code in configurations:
                scoped_configuration_codes.add(code)
    unscoped_active_configuration_codes = sorted(
        set(configurations) - scoped_configuration_codes
    )
    configurations = {
        code: row for code, row in configurations.items()
        if code in scoped_configuration_codes
    }

    for path in scope_files:
        payload = json.loads(path.read_text(encoding="utf-8"))
        technical_slots = payload.get("technical_slots", [])
        equipment = [str(item) for item in payload.get("equipment_attributes", [])]
        not_applicable = payload.get("not_applicable", {})
        technical_na = na_keys(
            not_applicable.get("technical", []) if isinstance(not_applicable, dict) else []
        )
        equipment_na = {
            item[0]
            for item in na_keys(
                not_applicable.get("equipment", [])
                if isinstance(not_applicable, dict)
                else []
            )
        }
        for ref in payload.get("configurations", []):
            if isinstance(ref, str):
                code, source = ref, ""
            else:
                code = str(ref.get("configuration_code", ""))
                source = str(ref.get("source_code", ""))
            if code not in configurations:
                continue
            # A technical slot may be source-specific. Count it only against
            # the exact source named by this configuration reference.
            applicable_technical = [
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
            ]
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
                    and not slot[2]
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
                            "gear_number": gear,
                        }
                        for attribute, fuel, gear in missing_technical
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
            str(slot["gear_number"]),
        )
        for item in config_results
        for slot in item["missing_technical_slots"]
    }
    unique_missing_equipment_slots = {
        (str(item["configuration_code"]), str(attribute))
        for item in config_results
        for attribute in item["missing_equipment_attributes"]
    }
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
        "classified_not_applicable_count": sum(
            int(item["classified_not_applicable"]) for item in config_results
        ),
        "candidate_count": len(ranked),
        "exhausted_source_candidate_count": exhausted_count,
        "eligible_candidate_count": len(ranked) - exhausted_count,
    }
    return {
        "version": 2,
        "as_of": scope_as_of_value,
        "kind": "existing_configuration_missing_data_analysis",
        "summary": summary,
        "configurations": config_results,
        "ranked_candidates": ranked,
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
        f"- Active configurations: {summary['active_configuration_count']}",
        f"- Completeness scopes: {summary['completeness_scope_count']}",
        f"- Scoped configurations: {summary['scoped_configuration_count']}",
        f"- Missing technical slots: {summary['missing_technical_count']}",
        f"- Missing equipment slots: {summary['missing_equipment_count']}",
        f"- Explicitly classified not applicable: {summary['classified_not_applicable_count']}",
        "- Candidates excluded from selection after an exhausted-source review: "
        f"{summary['exhausted_source_candidate_count']}",
        f"- Eligible candidates: {summary['eligible_candidate_count']}",
        "",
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
        print(
            "Completeness analysis reports and provenance sidecar regenerated; project state and package metadata unchanged."
        )
        return 0
    payload = apply(ROOT)
    print(render_markdown(payload), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
