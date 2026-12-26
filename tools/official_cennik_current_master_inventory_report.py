#!/usr/bin/env python3
"""Build a read-only live inventory of master rows for the six current cennik sources.

This generator deliberately does not rerun PDF analysis, the completed 75-price
comparison, or the completed 2,278-fact exact-fact ledger.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
REPORT_ID = "dacia_my26_current_cennik_live_master_inventory_20261226_001"
MANIFEST = "data/source_intake/official_cennik_source_priority_20261215.json"
TABLES = {
    "source_configuration_links": "data/master/source_configurations.csv",
    "catalogue_price_rows": "data/master/configuration_prices.csv",
    "commercial_mappings": "data/master/commercial_item_configurations.csv",
    "scalar_observations": "data/master/configuration_attribute_values.csv",
    "availability_observations": "data/master/configuration_attribute_availability.csv",
    "value_ranges": "data/master/configuration_attribute_value_ranges.csv",
}
INPUTS = (MANIFEST, "data/master/sources.csv", "data/master/configurations.csv", *TABLES.values())
RESIDUALS = [
    ("bigster-paired-dimensions", "Bigster", "page 7", "Paired 4x2/4x4 dimensions lack exact drivetrain pairing.", "semantic_deferral", "data/reporting/bigster_my26_20261102_remaining_pages_2_3_7_8_evidence_20261216_001.json"),
    ("sandero-ecog120-capacity", "Sandero / Sandero Stepway", "technical table", "Injection and LPG-capacity semantics remain ambiguous.", "semantic_deferral", "data/reporting/dacia_my26_cennik_technical_equipment_residual_coverage_20261121_001.json"),
    ("jogger-ecog120-elasticity", "Jogger", "page 9", "Four Eco-G 120 automatic elasticity slots are not stated in the current cennik.", "semantic_deferral", "data/reporting/jogger_current_cennik_20261208_reconciliation_20261218_001.json"),
    ("spring-p-marker", "Spring", "page 4", "P marker applicability has no authoritative legend.", "semantic_deferral", "data/reporting/spring_my26_price_commercial_matrix_reconciliation_20261116.json"),
    ("striker-hybrid155-co2", "Striker", "page 6", "Hybrid 155 CO2 pair lacks exact grade/wheel applicability.", "semantic_deferral", "data/reporting/striker_my26_technical_data_review_20261124_001.json"),
    ("duster-voltage", "Duster", "technical table", "230/260 V conflict remains unresolved.", "conflict", "data/reporting/dacia_my26_cennik_technical_equipment_residual_coverage_20261121_001.json"),
    ("jogger-metallic-paint", "Jogger", "commercial matrix", "Metallic-paint applicability remains unresolved.", "needs_review", "data/reporting/jogger_current_cennik_20261208_reconciliation_20261218_001.json"),
    ("bigster-hdc", "Bigster", "equipment matrix", "Hill-descent-control grade/drivetrain applicability remains unresolved.", "needs_review", "data/reporting/bigster_my26_20261001_hdc_applicability_evidence_review_20261119_001.json"),
    ("spring-power-battery", "Spring", "technical table", "Power/battery source conflict remains unresolved.", "conflict", "data/reporting/dacia_my26_cennik_technical_equipment_residual_coverage_20261121_001.json"),
    ("striker-tyre-interior", "Striker", "technical table", "Tyre fitment and interior-dimension applicability remain unresolved.", "needs_review", "data/reporting/striker_my26_technical_data_review_20261124_001.json"),
    ("sandero-interior-trim", "Sandero / Sandero Stepway", "technical/equipment pages", "Interior dimensions and trim semantics remain unresolved.", "needs_review", "data/reporting/dacia_my26_cennik_technical_equipment_residual_coverage_20261121_001.json"),
]


def _csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def _blob_sha(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()


def build_report(root: Path = ROOT, *, base_commit_sha: str | None = None,
                 generated_at: str | None = None) -> dict[str, Any]:
    manifest = json.loads((root / MANIFEST).read_text(encoding="utf-8"))
    current = manifest.get("current_sources")
    if not isinstance(current, list) or len(current) != 6:
        raise ValueError("current-source manifest must contain exactly six sources")
    codes = [item["source_code"] for item in current]
    if len(set(codes)) != 6:
        raise ValueError("current source codes must be unique")

    by_source = {
        item["source_code"]: {
            "model": item["model"], "document_date": item["document_date"],
            "source_code": item["source_code"], **{field: 0 for field in TABLES},
        } for item in current
    }
    for field, relative in TABLES.items():
        for row in _csv(root / relative):
            code = row.get("source_code", "")
            if code in by_source:
                by_source[code][field] += 1
    family_rows = list(by_source.values())
    totals = {field: sum(row[field] for row in family_rows) for field in TABLES}

    inputs = []
    for relative in INPUTS:
        data = (root / relative).read_bytes()
        inputs.append({
            "path": relative, "git_blob_sha": _blob_sha(data),
            "sha256": hashlib.sha256(data).hexdigest(),
        })
    timestamp = generated_at or datetime.now(timezone.utc).isoformat()
    if base_commit_sha is None:
        base_commit_sha = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=root, check=True,
            capture_output=True, text=True, timeout=15,
        ).stdout.strip()

    findings = [
        {"finding_id": "retained-exact-fact-ledger", "status": "resolved",
         "evidence_refs": ["GitHub Actions run 51999034361"], "last_verified_at": timestamp,
         "summary": "2,278 retained import-spec facts were already_correct; no duplicate declarations or master writes."},
        {"finding_id": "retained-catalogue-price-comparison", "status": "resolved",
         "evidence_refs": ["verified prior result 75/75"], "last_verified_at": timestamp,
         "summary": "75 retained exact catalogue-price facts matched; comparison was not rerun."},
        {"finding_id": "bigster-dimensions-already-present", "status": "resolved",
         "evidence_refs": ["retained Bigster Hybrid 155 dimension follow-up"], "last_verified_at": timestamp,
         "summary": "18 selected Bigster Hybrid 155 dimension slots were already present."},
        {"finding_id": "striker-page7-dimensions-already-present", "status": "resolved",
         "evidence_refs": ["data/reporting/striker_my26_technical_data_review_20261124_001.json"], "last_verified_at": timestamp,
         "summary": "121 Striker page-7 dimension observations were already present."},
    ]
    for key, model, page, reason, disposition, evidence in RESIDUALS:
        findings.append({
            "finding_id": key, "status": "needs_review",
            "evidence_refs": [evidence], "last_verified_at": timestamp,
            "summary": f"{model} — {page}: {reason}", "disposition": disposition,
        })

    return {
        "report_metadata": {
            "schema_version": 1, "report_id": REPORT_ID,
            "generated_at": timestamp, "reviewed_on": timestamp[:10],
            "repository": "xbodzio7/Dacia-Knowledge-Base",
            "base_commit_sha": base_commit_sha, "input_files": inputs,
            "scope": "Live inventory of source-linked master rows for the six manifest-selected Polish MY26 cennik families. Carries forward completed ledger and price receipts without rebuilding them; named residuals remain explicit.",
            "status": "needs_review",
        },
        "coverage": {
            "model_families": 6, **totals, "by_source": family_rows,
        },
        "prior_completed_evidence": {
            "exact_fact_ledger": {
                "run_id": 51999034361, "facts": 2278, "already_correct": 2278,
                "duplicate_declarations": 0, "master_writes": 0, "recomputed": False,
            },
            "catalogue_price_comparison": {"facts": 75, "matched": 75, "recomputed": False},
            "dimension_followups": {
                "bigster_hybrid155_slots_already_present": 18,
                "striker_page7_observations_already_present": 121,
            },
        },
        "findings": findings,
        "scope_boundary": [
            "Read-only inventory of existing master rows by the six current source codes; no master writes or import operations.",
            "Does not rerun the 2,278-fact ledger or the 75/75 catalogue-price comparison.",
            "Does not extract, render, OCR or recount PDFs and does not claim complete printed-cell reconciliation.",
            "Source-linked counts are inventory totals, not proof that every printed source cell has a correct natural-key mapping.",
            "Named conflicts and semantic deferrals remain open for exact evidence or approved attribute contracts.",
        ],
    }


def render_markdown(report: dict[str, Any]) -> str:
    meta, coverage = report["report_metadata"], report["coverage"]
    lines = [
        "# Dacia MY26 Current Cennik — Live Master Inventory and Residual Dispositions",
        "", f"Report ID: {meta['report_id']}", f"Generated: {meta['generated_at']}",
        f"Analysed commit: {meta['base_commit_sha']}", f"Status: {meta['status']}",
        f"Scope: {meta['scope']}", "", "## Current-source master inventory", "",
        "| Model | Date | Links | Price rows | Commercial mappings | Scalars | Availability | Ranges |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for row in coverage["by_source"]:
        lines.append(
            f"| {row['model']} | {row['document_date']} | {row['source_configuration_links']} | "
            f"{row['catalogue_price_rows']} | {row['commercial_mappings']} | "
            f"{row['scalar_observations']} | {row['availability_observations']} | {row['value_ranges']} |"
        )
    lines += [
        "", f"**Totals:** {coverage['source_configuration_links']} links; {coverage['catalogue_price_rows']} directly source-linked price rows; "
        f"{coverage['commercial_mappings']} commercial mappings; {coverage['scalar_observations']} scalar observations; "
        f"{coverage['availability_observations']} availability observations; {coverage['value_ranges']} ranges.",
        "", "## Reused completed results", "",
        "- Exact-fact ledger: 2,278/2,278 already correct (run 51999034361); not rebuilt.",
        "- Catalogue-price comparison: 75/75 matched; not rerun.",
        "- Bigster Hybrid 155 dimensions: 18 selected slots already present.",
        "- Striker page 7 dimensions: 121 observations already present.",
        "", "## Residual dispositions", "",
    ]
    for finding in report["findings"][4:]:
        lines.append(f"- **{finding['disposition']} — {finding['finding_id']}:** {finding['summary']}")
    lines += ["", "## Scope limits", ""] + [f"- {item}" for item in report["scope_boundary"]]
    return "\n".join(lines) + "\n"


def register_report(root: Path = ROOT) -> None:
    registry_path = root / "data/reporting/report_registry.json"
    registry = json.loads(registry_path.read_text(encoding="utf-8"))
    entry = {
        "report_id": REPORT_ID,
        "json_path": f"data/reporting/{REPORT_ID}.json",
        "markdown_path": f"data/reporting/{REPORT_ID}.md",
        "depends_on": [],
        "depends_on_paths": [],
    }
    reports = registry.get("reports")
    if not isinstance(reports, list):
        raise ValueError("report registry must contain a reports list")
    matches = [index for index, item in enumerate(reports) if item.get("report_id") == REPORT_ID]
    if len(matches) > 1:
        raise ValueError(f"duplicate registry entries for {REPORT_ID}")
    if matches:
        reports[matches[0]] = entry
    else:
        reports.append(entry)
    registry_path.write_text(json.dumps(registry, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json-output", default=f"data/reporting/{REPORT_ID}.json")
    parser.add_argument("--markdown-output", default=f"data/reporting/{REPORT_ID}.md")
    parser.add_argument("--base-commit-sha")
    args = parser.parse_args()
    report = build_report(ROOT, base_commit_sha=args.base_commit_sha)
    json_path, markdown_path = ROOT / args.json_output, ROOT / args.markdown_output
    json_path.parent.mkdir(parents=True, exist_ok=True)
    markdown_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    markdown_path.write_text(render_markdown(report), encoding="utf-8")
    register_report(ROOT)
    print(f"Generated {json_path.relative_to(ROOT)}, {markdown_path.relative_to(ROOT)} and report registry")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
