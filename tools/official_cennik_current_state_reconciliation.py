#!/usr/bin/env python3
"""Read-only six-family current-cennik evidence and master-contract reconciliation.

The runner deliberately reuses retained source-specific page reviews and importer
contracts. It verifies archived PDF identity/page counts, requires explicit
page-level dispositions for every physical page, fingerprints current master
inputs, and runs the existing six-model read-only importer audit. It never
extracts/renders PDFs, applies imports, or mutates master data.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import subprocess
import sys
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from official_cennik_current_master_contract_audit import audit
from official_cennik_current_source_preflight import validate as validate_source_preflight
from prior_analysis_receipt import load_validated_prior_report, PriorReceiptFingerprintMismatch

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = Path("data/source_intake/official_cennik_source_priority_20261215.json")
EXPECTED_PAGE_COUNTS = {
    "src_pl_sandero_stepway_price_my26_20261102": 9,
    "src_pl_duster_price_my26_20261102": 10,
    "src_pl_jogger_price_my26_20261208": 9,
    "src_pl_bigster_price_my26_20261102": 8,
    "src_pl_spring_price_my26_20260206": 7,
    "src_pl_striker_price_my26_20261102": 8,
}

MASTER_INPUTS = (
    "data/master/sources.csv",
    "data/master/source_configurations.csv",
    "data/master/configurations.csv",
    "data/master/configuration_prices.csv",
    "data/master/commercial_item_configurations.csv",
    "data/master/configuration_attribute_values.csv",
    "data/master/configuration_attribute_availability.csv",
    "data/master/configuration_attribute_value_ranges.csv",
)

# Every physical page has a retained review/disposition. Multiple reports may
# support a page; the registry is explicit so missing evidence fails closed.
PAGE_EVIDENCE: dict[str, dict[int, tuple[str, tuple[str, ...]]]] = {
    "src_pl_sandero_stepway_price_my26_20261102": {
        page: ("reviewed_source_to_master", ("data/reporting/sandero_stepway_price_my26_20261102_reconciliation.json",))
        for page in range(1, 10)
    },
    "src_pl_duster_price_my26_20261102": {
        page: ("reviewed_source_to_master_or_out_of_scope_legal", ("data/reporting/duster_price_list_20261102_commercial_reconciliation.json",))
        for page in range(1, 11)
    },
    "src_pl_jogger_price_my26_20261208": {
        1: ("current_catalogue_price_matrix_and_configuration_changes_reconciled", (
            "data/reporting/jogger_current_cennik_20261208_reconciliation_20261218_001.json",
        )),
        **{
            page: ("reused_text_identical_page_from_20261102_source", (
                "data/reporting/jogger_current_cennik_20261208_reconciliation_20261218_001.json",
                "data/source_intake/jogger_my26_20261208_capture.json",
                "data/reporting/jogger_my26_20261102_source_registration_and_paint_reconciliation_20261121_001.json",
            ))
            for page in range(2, 9)
        },
        9: ("current_technical_table_date_and_residuals_reconciled", (
            "data/reporting/jogger_current_cennik_20261208_reconciliation_20261218_001.json",
            "data/reporting/jogger_my26_20261102_source_registration_and_paint_reconciliation_20261121_001.json",
        )),
    },
    "src_pl_bigster_price_my26_20261102": {
        1: ("catalogue_price_matrix_reconciled", ("data/reporting/bigster_price_list_20261102_price_import.json",)),
        2: ("marketing_context_reviewed_no_master_import", ("data/reporting/bigster_my26_20261102_remaining_pages_2_3_7_8_evidence_20261216_001.json",)),
        3: ("trim_summary_reviewed_no_master_import", ("data/reporting/bigster_my26_20261102_remaining_pages_2_3_7_8_evidence_20261216_001.json",)),
        4: ("commercial_matrix_reconciled", ("data/reporting/bigster_price_list_20261001_20261102_commercial_matrix_reconciliation.json",)),
        5: ("commercial_matrix_reconciled", ("data/reporting/bigster_price_list_20261001_20261102_commercial_matrix_reconciliation.json",)),
        6: ("technical_table_reconciled_with_dated_voltage_import", (
            "data/reporting/dacia_my26_cennik_technical_equipment_residual_coverage_20261121_001.json",
            "data/reporting/bigster_my26_20261102_hybrid155_voltage_import_20261212_001.json",
            "data/reporting/bigster_my26_20261102_hybrid155_voltage_impact_revalidation_20261216_001.json",
        )),
        7: ("dimensions_reviewed_semantic_mapping_deferred", ("data/reporting/bigster_my26_20261102_remaining_pages_2_3_7_8_evidence_20261216_001.json",)),
        8: ("legal_commercial_context_reviewed_no_master_import", ("data/reporting/bigster_my26_20261102_remaining_pages_2_3_7_8_evidence_20261216_001.json",)),
    },
    "src_pl_spring_price_my26_20260206": {
        page: ("reviewed_source_to_master_with_named_cell_dispositions", ("data/reporting/spring_my26_price_commercial_matrix_reconciliation_20261116.json",))
        for page in range(1, 8)
    },
    "src_pl_striker_price_my26_20261102": {
        1: ("catalogue_prices_reconciled", ("data/reporting/striker_my26_catalogue_price_import_20261122_001.json",)),
        2: ("retained_source_text_reviewed_no_master_import", ("data/reporting/striker_my26_pages_2_8_existing_text_artifact_review_20261216_001.json",)),
        3: ("equipment_matrix_reconciled", ("data/reporting/striker_my26_equipment_page3_5_matrix_import_20261209_001.json",)),
        4: ("equipment_matrix_reconciled", ("data/reporting/striker_my26_equipment_page3_5_matrix_import_20261209_001.json",)),
        5: ("equipment_options_packages_reconciled", (
            "data/reporting/striker_my26_equipment_page3_5_matrix_import_20261209_001.json",
            "data/reporting/striker_my26_priced_options_packages_matrix_20261124_001.json",
        )),
        6: ("technical_scalars_ranges_reconciled", ("data/reporting/striker_my26_technical_data_review_20261124_001.json",)),
        7: ("technical_dimensions_reviewed_with_named_deferrals", ("data/reporting/striker_my26_technical_data_review_20261124_001.json",)),
        8: ("legal_context_reviewed_no_master_import", ("data/reporting/striker_my26_pages_2_8_existing_text_artifact_review_20261216_001.json",)),
    },
}

NAMED_DEFERRALS = [
    {
        "model": "Bigster",
        "page": 7,
        "item": "paired 4x2/4x4 dimensions",
        "reason": "The diagram does not establish a safe exact pairing for all paired values; do not infer drivetrain mapping.",
        "blocking": False,
    },
    {
        "model": "Sandero / Sandero Stepway",
        "item": "Eco-G 120 injection and LPG-capacity semantics",
        "reason": "The source wording does not establish fuel-specific injection or total-versus-fillable capacity semantics.",
        "blocking": False,
    },
    {
        "model": "Jogger",
        "page": 3,
        "item": "historical October special-paint text-layer delta",
        "reason": "The November source and current master are retained; historical extracted-text discrepancy remains separate and non-blocking.",
        "blocking": False,
    },
    {
        "model": "Jogger",
        "page": 9,
        "item": "Eco-G 120 automatic 80–120 km/h elasticity for LPG and petrol",
        "reason": "The 2026-12-08 cennik does not state these four fuel/configuration slots; earlier Eco-G 100/manual brochure values are not transferable across powertrain/transmission variants.",
        "blocking": False,
    },
    {
        "model": "Spring",
        "page": 4,
        "item": "P marker applicability",
        "reason": "P is not interpreted as optional, standard, unavailable or package-included without an authoritative legend.",
        "blocking": False,
    },
    {
        "model": "Striker",
        "page": 6,
        "item": "Hybrid 155 CO2 95/96",
        "reason": "The printed pair has no exact grade/wheel applicability crosswalk.",
        "blocking": False,
    },
]


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _blob_sha(path: Path) -> str:
    data = path.read_bytes()
    return hashlib.sha1(
        b"blob " + str(len(data)).encode("ascii") + bytes([0]) + data
    ).hexdigest()


def _evidence_fingerprints(root: Path, report_paths: tuple[str, ...]) -> list[dict[str, str]]:
    """Bind each page disposition to the exact retained report bytes."""
    fingerprints = []
    for relative in report_paths:
        path = root / relative
        if path.is_file():
            fingerprints.append({
                "path": relative,
                "sha256": _sha256(path),
                "git_blob_sha": _blob_sha(path),
            })
    return fingerprints


def _pdf_page_count(path: Path) -> int:
    for module_name in ("pypdf", "PyPDF2"):
        try:
            module = __import__(module_name)
        except ImportError:
            continue
        return len(module.PdfReader(str(path)).pages)
    executable = shutil.which("pdfinfo")
    if executable is None:
        raise RuntimeError("neither pypdf/PyPDF2 nor pdfinfo is available")
    completed = subprocess.run(
        [executable, str(path)], check=True, capture_output=True, text=True, timeout=30
    )
    for line in completed.stdout.splitlines():
        if line.startswith("Pages:"):
            return int(line.split(":", 1)[1].strip())
    raise RuntimeError("pdfinfo did not report a physical page count")


def validate_page_evidence(root: Path, manifest: dict[str, Any]) -> dict[str, Any]:
    errors: list[str] = []
    results: list[dict[str, Any]] = []
    for source in manifest.get("current_sources", []):
        code = source.get("source_code")
        path_value = source.get("repository_path")
        expected_pages = EXPECTED_PAGE_COUNTS.get(str(code))
        source_path = root / str(path_value)
        page_map = PAGE_EVIDENCE.get(str(code), {})
        if not source_path.is_file():
            errors.append(f"{code}: archived PDF is missing: {path_value}")
            continue
        actual_sha = _sha256(source_path)
        if actual_sha != source.get("sha256"):
            errors.append(f"{code}: archived PDF SHA-256 mismatch")
        try:
            actual_pages = _pdf_page_count(source_path)
        except Exception as exc:  # PyMuPDF exposes several parse exception types.
            errors.append(f"{code}: cannot read archived PDF page count: {exc}")
            continue
        if actual_pages != expected_pages:
            errors.append(f"{code}: expected {expected_pages} pages, found {actual_pages}")
        expected_page_set = set(range(1, actual_pages + 1))
        if set(page_map) != expected_page_set:
            missing = sorted(expected_page_set - set(page_map))
            extra = sorted(set(page_map) - expected_page_set)
            errors.append(f"{code}: page evidence coverage mismatch; missing={missing}, extra={extra}")
        pages: list[dict[str, Any]] = []
        for page in sorted(page_map):
            disposition, report_paths = page_map[page]
            missing_reports = [p for p in report_paths if not (root / p).is_file()]
            if missing_reports:
                errors.append(f"{code} page {page}: missing evidence reports {missing_reports}")
            pages.append({
                "page": page,
                "disposition": disposition,
                "evidence_reports": list(report_paths),
                "evidence_report_fingerprints": _evidence_fingerprints(root, report_paths),
                "evidence_files_present": not missing_reports,
            })
        results.append({
            "model": source.get("model"),
            "source_code": code,
            "document_date": source.get("document_date"),
            "repository_path": path_value,
            "expected_page_count": expected_pages,
            "actual_page_count": actual_pages,
            "archive_sha256": actual_sha,
            "archive_sha256_verified": actual_sha == source.get("sha256"),
            "pages": pages,
            "page_coverage_complete": set(page_map) == expected_page_set and not any(
                not page["evidence_files_present"] for page in pages
            ),
        })
    return {
        "status": "pass" if not errors else "fail",
        "sources_checked": len(results),
        "physical_pages_covered": sum(len(item["pages"]) for item in results),
        "all_page_evidence_present": not errors,
        "sources": results,
        "errors": errors,
    }


PRICE_FACT_REPORTS = {
    "Spring": "data/reporting/spring_my26_price_commercial_matrix_reconciliation_20261116.json",
    "Sandero / Sandero Stepway": "project/sources/sandero_stepway_price_my26_20261102_import_spec.json",
    "Duster": "data/reporting/duster_price_list_20261102_commercial_reconciliation.json",
    "Jogger": "data/reporting/jogger_current_cennik_20261208_reconciliation_20261218_001.json",
    "Striker": "data/reporting/striker_my26_catalogue_price_import_20261122_001.json",
    "Bigster": "data/reporting/bigster_price_list_20261102_price_import.json",
}
PRICE_MASTER = "data/master/configuration_prices.csv"
DUSTER_PRICE_FACTS = {
"duster_iii_essential_ecog120_4x2_manual": "82000",
"duster_iii_expression_ecog120_4x2_manual": "90000",
"duster_iii_extreme_ecog120_4x2_manual": "96000",
"duster_iii_journey_ecog120_4x2_manual": "96200",
"duster_iii_expression_ecog120_4x2_automatic": "96900",
"duster_iii_extreme_ecog120_4x2_automatic": "102900",
"duster_iii_journey_ecog120_4x2_automatic": "103100",
"duster_iii_expression_mildhybrid140_4x2_manual": "97600",
"duster_iii_extreme_mildhybrid140_4x2_manual": "103600",
"duster_iii_journey_mildhybrid140_4x2_manual": "103800",
"duster_iii_expression_hybrid155_4x2_automatic": "112100",
"duster_iii_extreme_hybrid155_4x2_automatic": "118100",
"duster_iii_journey_hybrid155_4x2_automatic": "118300",
"duster_iii_expression_hybridg150_4x4_automatic": "119900",
"duster_iii_extreme_hybridg150_4x4_automatic": "125900",
"duster_iii_journey_hybridg150_4x4_automatic": "126100",
}



def compare_retained_catalogue_prices(root: Path = ROOT) -> dict[str, Any]:
    """Compare retained exact price cells with current master natural keys."""
    with (root / PRICE_MASTER).open(encoding="utf-8", newline="") as handle:
        master_rows = list(csv.DictReader(handle))
    facts: list[dict[str, Any]] = []
    for model, relative in PRICE_FACT_REPORTS.items():
        report = json.loads((root / relative).read_text(encoding="utf-8"))
        if model == "Duster":
            source_code = report["source"]["source_code"]
            prior_source = report["reconciliation"]["catalogue_prices"]["previous_source"]
            for configuration_code, amount in DUSTER_PRICE_FACTS.items():
                facts.append({
                    "model": model, "page": 1, "configuration_code": configuration_code,
                    "amount": int(amount), "source_code": source_code,
                    "master_source_code": prior_source, "price_date": "2026-09-01",
                    "source_confirmation_date": "2026-11-02",
                    "evidence_report": relative,
                    "prior_disposition": "current_page_1_prices_confirmed_unchanged_vs_prior_source",
                })
        elif model == "Jogger":
            source_code = report["source_code"]
            document_date = report["effective_from"]
            prior_source = report["catalogue"]["reused_price_master_source_code"]
            prior_rows = [
                row for row in master_rows
                if row.get("source_code") == prior_source
                and row.get("configuration_code", "").startswith("jogger_")
                and row.get("market") == "PL" and row.get("price_type") == "catalog_gross"
            ]
            if len(prior_rows) != report["catalogue"]["reused_previous_price_cells"]:
                raise ValueError("Jogger prior-source rows do not match reused December catalogue cell count")
            for row in prior_rows:
                facts.append({
                    "model": model, "page": 1, "configuration_code": row["configuration_code"],
                    "amount": int(row["amount"]), "source_code": source_code,
                    "master_source_code": prior_source, "price_date": row["price_date"],
                    "source_confirmation_date": document_date,
                    "evidence_report": relative,
                    "prior_disposition": "current_page_1_prices_confirmed_unchanged_vs_prior_edition",
                })
            for item in report["catalogue"]["new_price_rows"]:
                facts.append({
                    "model": model, "page": 1, "configuration_code": item["configuration_code"],
                    "amount": int(item["amount"]), "source_code": source_code,
                    "price_date": item["price_date"], "evidence_report": relative,
                    "prior_disposition": "new_current_configuration_price_imported",
                })
        elif model == "Sandero / Sandero Stepway":
            source_code = report["source"]["code"]
            document_date = report["source"]["document_date"]
            for item in report.get("configuration_prices", []):
                facts.append({
                    "model": model, "page": 1,
                    "configuration_code": item["configuration_code"],
                    "amount": int(item["amount"]),
                    "source_code": source_code,
                    "price_date": item["price_date"],
                    "evidence_report": relative,
                    "prior_disposition": "exact_price_in_retained_import_spec",
                })
            for item in report.get("unchanged_price_confirmations", []):
                facts.append({
                    "model": model, "page": 1,
                    "configuration_code": item["configuration_code"],
                    "amount": int(item["amount"]),
                    "source_code": source_code,
                    "master_source_code": "src_pl_sandero_stepway_price_my26_20260811",
                    "price_date": "2026-08-11",
                    "source_confirmation_date": document_date,
                    "evidence_report": relative,
                    "prior_disposition": "unchanged_price_confirmed_in_retained_import_spec",
                })
        elif model == "Spring":
            source_code = report["source_code"]
            document_date = report["source"]["document_date"]
            for item in report.get("dispositions", []):
                if item.get("master_target") != "configuration_prices.csv":
                    continue
                fact_text = str(item.get("fact", ""))
                amount_text = fact_text.split()[0] if fact_text else ""
                if amount_text.isdigit():
                    facts.append({
                        "model": model, "page": item.get("page"),
                        "configuration_code": item.get("configuration"),
                        "amount": int(amount_text), "source_code": source_code,
                        "price_date": document_date, "evidence_report": relative,
                        "prior_disposition": item.get("disposition"),
                    })
        elif model == "Striker":
            source = report["source"]
            for item in report.get("page_1_matrix", []):
                facts.append({
                    "model": model, "page": 1,
                    "configuration_code": item["configuration_code"],
                    "amount": int(item["amount"]),
                    "source_code": source["source_code"],
                    "price_date": source["document_date"],
                    "evidence_report": relative,
                    "prior_disposition": "imported_from_retained_page_1_matrix",
                })
        else:
            source_code = report["source_code"]
            document_date = report["source"]["document_date"]
            for item in report.get("prices", []):
                facts.append({
                    "model": model, "page": 1,
                    "configuration_code": item["configuration_code"],
                    "amount": int(item["amount"]),
                    "source_code": source_code,
                    "price_date": item["price_date"],
                    "evidence_report": relative,
                    "prior_disposition": "imported_from_retained_page_1_price_matrix",
                })
    dispositions: list[dict[str, Any]] = []
    for fact in facts:
        candidates = [
            row for row in master_rows
            if row.get("configuration_code") == fact["configuration_code"]
            and row.get("source_code") == fact.get("master_source_code", fact["source_code"])
            and row.get("market") == "PL"
            and row.get("price_type") == "catalog_gross"
        ]
        exact = [
            row for row in candidates
            if row.get("amount") == str(fact["amount"])
            and row.get("currency_code") == "PLN"
            and row.get("price_date") == fact["price_date"]
        ]
        if len(exact) == 1 and len(candidates) == 1:
            disposition = "already_correct"
        elif not candidates:
            disposition = "missing_importable"
        elif len(candidates) > 1:
            disposition = "needs_review"
        elif not exact:
            disposition = "requires_update"
        else:
            disposition = "needs_review"
        dispositions.append({
            **fact, "market": "PL", "price_type": "catalog_gross",
            "currency_code": "PLN", "master_match_count": len(candidates),
            "exact_match_count": len(exact),
            "master_row_ids": [row.get("id") for row in candidates],
            "disposition": disposition,
            "prior_disposition_is_stale": (
                fact.get("prior_disposition") == "missing_importable"
                and disposition == "already_correct"
            ),
        })
    counts: dict[str, int] = {}
    for item in dispositions:
        key = item["disposition"]
        counts[key] = counts.get(key, 0) + 1
    not_comparable = [
        {"model": model, "reason": "Retained evidence has no exact row-level catalogue-price facts; PDF extraction/rendering was not repeated."}
        for model in ()
    ]
    return {
        "status": "pass" if counts.get("already_correct", 0) == len(dispositions) else "review_required",
        "comparison_scope": "retained exact catalogue-price facts only; not a six-family full reconciliation",
        "machine_comparable_models": sorted({item["model"] for item in facts}),
        "not_machine_comparable_models": not_comparable,
        "facts_compared": len(dispositions), "disposition_counts": counts,
        "dispositions": dispositions, "master_rows_read": len(master_rows),
        "master_mutations": 0, "pdf_operations": 0,
    }


def run(root: Path = ROOT) -> dict[str, Any]:
    receipt_path = "data/source_intake/dacia_my26_prior_analysis_receipt_51999034361.json"
    try:
        retained_report, reuse_provenance = load_validated_prior_report(root, receipt_path)
    except PriorReceiptFingerprintMismatch as exc:
        return {
            "status": "blocked_prior_receipt_fingerprint_mismatch",
            "errors": exc.differences,
            "master_mutations": 0,
            "pdf_operations": 0,
        }
    except (OSError, ValueError, RuntimeError, KeyError) as exc:
        return {
            "status": "blocked_prior_receipt_error",
            "errors": [str(exc)],
            "master_mutations": 0,
            "pdf_operations": 0,
        }

    try:
        manifest = json.loads((root / MANIFEST).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return {"status": "blocked_input_error", "errors": [str(exc)]}

    source_preflight = validate_source_preflight(root)
    page_evidence = validate_page_evidence(root, manifest)
    contract_audit = audit(root)
    # Reuse the exact immutable prior results. Never recompute either analysis.
    source_to_master_price_comparison = retained_report["source_to_master_price_comparison"]
    exact_fact_ledger = retained_report["exact_fact_ledger"]
    input_fingerprints = retained_report["current_master_input_fingerprints"]

    errors = []
    if source_preflight.get("status") != "pass":
        errors.extend(source_preflight.get("errors", ["source preflight failed"]))
    if page_evidence.get("status") != "pass":
        errors.extend(page_evidence.get("errors", ["page evidence validation failed"]))
    if contract_audit.get("status") != "pass":
        errors.append("six-model importer contract audit did not pass")

    try:
        main_sha = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=root, check=True,
            capture_output=True, text=True, timeout=15,
        ).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        main_sha = None

    return {
        "schema_version": 1,
        "report_id": "dacia_my26_current_cennik_page_evidence_reconciliation",
        "kind": "read_only_current_cennik_source_to_master_evidence_reconciliation",
        "status": "pass" if not errors else "fail",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "repository_head_sha": main_sha,
        "prior_analysis_reuse": reuse_provenance,
        "current_source_preflight": source_preflight,
        "page_evidence_reconciliation": page_evidence,
        "six_model_importer_contract_audit": contract_audit,
        "source_to_master_price_comparison": source_to_master_price_comparison,
        "exact_fact_ledger": exact_fact_ledger,
        "current_master_input_fingerprints": input_fingerprints,
        "named_non_blocking_deferrals": retained_report.get("named_non_blocking_deferrals", NAMED_DEFERRALS),
        "scope_boundary": [
            "Read-only: no master-data writes, import/apply operations, package activation, PDF extraction or rendering.",
            "Reuses the immutable prior exact-fact ledger and catalogue-price comparison only after archive SHA-256 and every retained live-input fingerprint match.",
            "A fingerprint mismatch blocks reuse and lists every differing input; the ledger and price comparison are never recomputed automatically.",
            "Uses retained source-specific page reviews and existing import specifications; it does not re-extract or independently OCR/parse printed cells.",
            "The importer audit checks existing model master/import contracts. The row-level price comparison consumes retained exact price facts for all six families; it remains a price-only check, not a full equipment/technical cell audit.",
            "A PASS means archive identity, all retained input fingerprints, page coverage, retained evidence references and all six importer contracts are valid; semantic deferrals remain explicit.",
        ],
        "errors": errors,
    }


def render_markdown(report: dict[str, Any]) -> str:
    page = report.get("page_evidence_reconciliation", {})
    lines = [
        "# Dacia MY26 Current Cennik — Six-Family Source-to-Master Reconciliation",
        "",
        f"Report ID: {report.get('report_metadata', {}).get('report_id', report.get('report_id', 'unknown'))}",
        f"Generated: {report.get('report_metadata', {}).get('generated_at', report.get('generated_at_utc', 'unknown'))}",
        f"Analysed commit: {report.get('report_metadata', {}).get('base_commit_sha', report.get('repository_head_sha') or 'unavailable')}",
        f"Status: {report.get('report_metadata', {}).get('status', report.get('status', 'unknown'))}",
        f"Scope: {report.get('report_metadata', {}).get('scope', 'unavailable')}",
        f"- **Status:** {report.get('status', 'unknown')}",
        f"- **Generated:** {report.get('generated_at_utc', 'unknown')}",
        f"- **Main snapshot:** {report.get('repository_head_sha') or 'unavailable'}",
        f"- **Prior analysis run:** {report.get('prior_analysis_reuse', {}).get('run_id', 'not reused')}",
        f"- **Validated fingerprinted paths:** {report.get('prior_analysis_reuse', {}).get('fingerprinted_paths', 0)}",
        "",
        "## Current cennik page coverage",
        "",
        "| Family | Source code | Physical pages | Dispositioned pages | Status |",
        "|---|---|---:|---:|---|",
    ]
    for source in page.get("sources", []):
        lines.append(
            f"| {source.get('model', source.get('source_code', ''))} | {source.get('source_code', '')} | "
            f"{source.get('actual_page_count', 0)} | {len(source.get('pages', []))} | {source.get('status', 'unknown')} |"
        )
    ledger = report.get("exact_fact_ledger", {})
    price = report.get("source_to_master_price_comparison", {})
    lines += [
        "",
        "## Reused exact-fact and price results",
        "",
        f"- Exact-fact ledger: **{ledger.get('facts_compared', 0)}** facts; dispositions {json.dumps(ledger.get('disposition_counts', {}), ensure_ascii=False)}.",
        f"- Catalogue prices: **{price.get('facts_compared', 0)}** facts; dispositions {json.dumps(price.get('disposition_counts', {}), ensure_ascii=False)}.",
        "- Both analyses are reused from the immutable artifact after archive and live-input fingerprint validation; neither is recomputed.",
        "",
        "## Semantic deferrals",
        "",
    ]
    for item in report.get("named_non_blocking_deferrals", []):
        page_label = f" (page {item['page']})" if item.get("page") else ""
        lines.append(f"- **{item.get('model', 'Unassigned')} — {item.get('item', 'Unspecified')}**{page_label}: {item.get('reason', '')}")
    lines += ["", "## Scope and safeguards", ""]
    lines.extend(f"- {item}" for item in report.get("scope_boundary", []))
    if report.get("errors"):
        lines += ["", "## Blocking errors", ""]
        lines.extend(f"- {item}" for item in report["errors"])
    return "\n".join(lines) + "\n"


def register_report(root: Path, report_id: str, report: dict[str, Any]) -> None:
    registry_path = root / "data/reporting/report_registry.json"
    registry = json.loads(registry_path.read_text(encoding="utf-8"))
    fingerprint_paths = set()
    ledger = report.get("exact_fact_ledger", {})
    fingerprint_paths.update(ledger.get("spec_fingerprints", {}).keys())
    fingerprint_paths.update(ledger.get("master_fingerprints", {}).keys())
    fingerprint_paths.update(
        item["path"] for item in report.get("current_master_input_fingerprints", [])
        if item.get("path")
    )
    for source in report.get("page_evidence_reconciliation", {}).get("sources", []):
        if source.get("repository_path"):
            fingerprint_paths.add(source["repository_path"])
        for page in source.get("pages", []):
            fingerprint_paths.update(
                item["path"] for item in page.get("evidence_report_fingerprints", [])
                if item.get("path")
            )
    fingerprint_paths.add(
        "project/sources/sandero_stepway_price_my26_20261102_import_spec.json"
    )
    registered_report_paths = {
        "data/reporting/bigster_my26_20261102_hybrid155_voltage_import_20261212_001.json": "bigster_my26_20261102_hybrid155_voltage_import_20261212_001",
        "data/reporting/dacia_my26_cennik_technical_equipment_residual_coverage_20261121_001.json": "dacia_my26_cennik_technical_equipment_residual_coverage_assessment_20261121_001",
        "data/reporting/jogger_current_cennik_20261208_reconciliation_20261218_001.json": "jogger_current_cennik_20261208_reconciliation_20261218_001",
        "data/reporting/jogger_my26_20261102_source_registration_and_paint_reconciliation_20261121_001.json": "jogger_my26_20261102_source_registration_and_paint_reconciliation_20261121_001",
        "data/reporting/striker_my26_equipment_page3_5_matrix_import_20261209_001.json": "striker_my26_equipment_page3_5_matrix_import_20261209_001",
        "data/reporting/striker_my26_priced_options_packages_matrix_20261124_001.json": "striker_my26_priced_options_packages_matrix_20261124_001",
        "data/reporting/striker_my26_technical_data_review_20261124_001.json": "striker_my26_technical_data_review_20261124_001",
    }
    input_paths = sorted({
        str(MANIFEST),
        "data/source_intake/dacia_my26_prior_analysis_receipt_51999034361.json",
        "tools/official_cennik_current_state_reconciliation.py",
        "tools/prior_analysis_receipt.py",
        *MASTER_INPUTS,
        *fingerprint_paths,
    })
    input_files = []
    for relative in input_paths:
        path = root / relative
        if not path.is_file():
            raise ValueError(f"cannot fingerprint missing report input: {relative}")
        input_files.append({
            "path": relative,
            "sha256": _sha256(path),
            "git_blob_sha": _blob_sha(path),
        })
    base_commit = report.get("repository_head_sha")
    if not isinstance(base_commit, str) or len(base_commit) != 40:
        raise ValueError("report snapshot must contain a full base commit SHA")
    report["report_metadata"] = {
        "schema_version": 1,
        "report_id": report_id,
        "generated_at": report["generated_at_utc"],
        "repository": "xbodzio7/Dacia-Knowledge-Base",
        "base_commit_sha": base_commit,
        "input_files": input_files,
        "scope": "Six-family current MY26 Polish cennik source-to-master evidence reconciliation; read-only, with retained analyses reused after fingerprint validation.",
        "status": "current",
    }
    direct_report_paths = {
        path for path in input_paths
        if path.startswith("data/reporting/") and path.endswith(".json")
    }
    entry = {
        "report_id": report_id,
        "json_path": f"data/reporting/{report_id}.json",
        "markdown_path": f"data/reporting/{report_id}.md",
        "depends_on": sorted(set(registered_report_paths.values())),
        # Registry paths are reserved for direct report JSON inputs only.
        # Source files, master CSVs, PDFs and tools are fingerprinted in
        # report_metadata.input_files, not declared as report dependencies.
        "depends_on_paths": sorted(
            direct_report_paths - set(registered_report_paths)
        ),
    }
    reports = registry.get("reports")
    if not isinstance(reports, list):
        raise ValueError("report registry must contain a reports list")
    matches = [index for index, item in enumerate(reports) if item.get("report_id") == report_id]
    if len(matches) > 1:
        raise ValueError(f"duplicate registry entries for {report_id}")
    if matches:
        reports[matches[0]] = entry
    else:
        reports.append(entry)
    registry_path.write_text(json.dumps(registry, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="emit machine-readable JSON")
    parser.add_argument("--json-output", default="data/reporting/dacia_my26_current_cennik_page_evidence_reconciliation.json")
    parser.add_argument("--markdown-output", default="data/reporting/dacia_my26_current_cennik_page_evidence_reconciliation.md")
    args = parser.parse_args()
    result = run()
    if result.get("status") == "pass":
        json_path, markdown_path = ROOT / args.json_output, ROOT / args.markdown_output
        json_path.parent.mkdir(parents=True, exist_ok=True)
        markdown_path.parent.mkdir(parents=True, exist_ok=True)
        register_report(ROOT, "dacia_my26_current_cennik_page_evidence_reconciliation", result)
        json_path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        markdown_path.write_text(render_markdown(result), encoding="utf-8")
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print("Current official Polish MY26 cennik evidence reconciliation: " + result["status"].upper())
        print(f"Sources: {result.get('page_evidence_reconciliation', {}).get('sources_checked', 0)}; "
              f"physical pages: {result.get('page_evidence_reconciliation', {}).get('physical_pages_covered', 0)}")
        for error in result.get("errors", []):
            print("ERROR: " + error)
        for item in result.get("named_non_blocking_deferrals", []):
            print(f"DEFERRED: {item['model']} — {item['item']}")
    return 0 if result["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
