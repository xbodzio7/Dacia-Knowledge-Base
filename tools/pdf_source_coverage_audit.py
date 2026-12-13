#!/usr/bin/env python3
"""Audit registered PDF sources against existing durable page-level evidence."""

from __future__ import annotations

import argparse
import csv
import json
import re
import subprocess
import sys
from collections import Counter
from io import StringIO
from pathlib import PurePosixPath
from typing import Any


SHA256_RE = re.compile(r"^[0-9a-f]{64}$")


class CoverageAuditError(ValueError):
    """Raised when source/evidence registries cannot be reconciled safely."""


def _read_csv(text: str, label: str) -> list[dict[str, str]]:
    try:
        rows = list(csv.DictReader(StringIO(text)))
    except csv.Error as exc:
        raise CoverageAuditError(f"{label} is not valid CSV: {exc}") from exc
    if not rows:
        raise CoverageAuditError(f"{label} has no data rows")
    return rows


def build_coverage_audit(
    sources_csv: str,
    candidate_ledger: dict[str, Any],
    page_inventory_csv: str,
    tracked_pdf_paths: list[str],
    native_page_ledger: dict[str, Any] | None = None,
    spring_brochure_report: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Build a conservative coverage map; never infer processing from missing candidates."""
    source_rows = _read_csv(sources_csv, "source registry")
    inventory_rows = _read_csv(page_inventory_csv, "configurator page inventory")
    tracked = {PurePosixPath(path).as_posix() for path in tracked_pdf_paths if path.lower().endswith(".pdf")}

    registered = [
        row for row in source_rows
        if (row.get("file_path") or "").lower().split("?", 1)[0].endswith(".pdf")
    ]
    if not registered:
        raise CoverageAuditError("source registry contains no PDF rows")

    ledger_sources = candidate_ledger.get("sources")
    candidates = candidate_ledger.get("candidates")
    if not isinstance(ledger_sources, list) or not isinstance(candidates, list):
        raise CoverageAuditError("candidate ledger must contain sources and candidates arrays")

    ledger_by_code: dict[str, dict[str, Any]] = {}
    for item in ledger_sources:
        code = item.get("source_code")
        if not isinstance(code, str) or not code or code in ledger_by_code:
            raise CoverageAuditError("candidate ledger has a missing or duplicate source_code")
        ledger_by_code[code] = item

    candidate_pages: dict[str, set[int]] = {}
    for candidate in candidates:
        code = candidate.get("source_code")
        page = candidate.get("page")
        if isinstance(code, str) and isinstance(page, int):
            candidate_pages.setdefault(code, set()).add(page)

    registered_by_code = {row.get("code", ""): row for row in registered}
    candidate_counts = Counter(
        item.get("source_code") for item in candidates if isinstance(item.get("source_code"), str)
    )
    for code, item in ledger_by_code.items():
        registry_row = registered_by_code.get(code)
        if registry_row is None:
            raise CoverageAuditError(f"candidate-ledger source is absent from source registry: {code}")
        registry_sha = (registry_row.get("sha256") or "").lower()
        ledger_sha = (item.get("source_sha256") or "").lower()
        if not registry_sha or registry_sha != ledger_sha:
            raise CoverageAuditError(f"candidate-ledger source identity mismatch for {code}")
        if item.get("candidate_count") != candidate_counts.get(code, 0):
            raise CoverageAuditError(f"candidate count mismatch for {code}")
        declared_pages = item.get("declared_pages")
        if not isinstance(declared_pages, int) or declared_pages < 1:
            raise CoverageAuditError(f"invalid declared page count for {code}")
        if any(page < 1 or page > declared_pages for page in candidate_pages.get(code, set())):
            raise CoverageAuditError(f"candidate page outside declared source range for {code}")

    native_page_ledger = native_page_ledger or {"documents": []}
    native_documents = native_page_ledger.get("documents")
    if not isinstance(native_documents, list):
        raise CoverageAuditError("native configurator page ledger must contain a documents array")
    native_by_code: dict[str, dict[str, Any]] = {}
    for document in native_documents:
        code = document.get("source_code")
        if not isinstance(code, str) or not code or code in native_by_code:
            raise CoverageAuditError("native page ledger has a missing or duplicate source_code")
        registry_row = registered_by_code.get(code)
        if registry_row is None:
            raise CoverageAuditError(f"native page-ledger source is absent from source registry: {code}")
        source_sha = (document.get("sha256") or "").lower()
        registry_sha = (registry_row.get("sha256") or "").lower()
        if not source_sha or source_sha != registry_sha:
            raise CoverageAuditError(f"native page-ledger source identity mismatch for {code}")
        pages = document.get("pages_ledger")
        page_total = document.get("pages")
        if not isinstance(pages, list) or not isinstance(page_total, int) or page_total < 1:
            raise CoverageAuditError(f"invalid native page ledger for {code}")
        page_numbers = [item.get("page") for item in pages]
        if page_numbers != list(range(1, page_total + 1)):
            raise CoverageAuditError(f"native page ledger is incomplete or non-contiguous for {code}")
        for item in pages:
            if not SHA256_RE.fullmatch(item.get("text_sha256", "")) or not SHA256_RE.fullmatch(item.get("render_sha256", "")):
                raise CoverageAuditError(f"invalid native page digest for {code}")
        native_by_code[code] = document

    spring_report_source = None
    if spring_brochure_report is not None:
        spring_sources = spring_brochure_report.get("sources")
        if not isinstance(spring_sources, list):
            raise CoverageAuditError("Spring brochure reconciliation must contain a sources array")
        spring_report_source = next(
            (item for item in spring_sources if item.get("source_code") == "src_pl_spring_brochure_20260219"),
            None,
        )
        if spring_report_source is None:
            raise CoverageAuditError("Spring brochure source is absent from its reconciliation report")
        registry_row = registered_by_code.get(spring_report_source["source_code"])
        if registry_row is None or (registry_row.get("sha256") or "").lower() != (spring_report_source.get("sha256") or "").lower():
            raise CoverageAuditError("Spring brochure report source identity mismatch")
        if spring_brochure_report.get("closure_checks", {}).get("all_22_brochure_pages_have_rendered_page_inventory") is not True:
            raise CoverageAuditError("Spring brochure report does not attest a complete rendered page inventory")

    inventory_by_code: dict[str, list[dict[str, str]]] = {}
    for row in inventory_rows:
        code = row.get("configuration_code", "")
        if not code:
            raise CoverageAuditError("configurator page inventory contains a row without configuration_code")
        inventory_by_code.setdefault(code, []).append(row)

    source_results: list[dict[str, Any]] = []
    seen_codes: set[str] = set()
    for row in registered:
        code = row.get("code", "")
        if not code or code in seen_codes:
            raise CoverageAuditError("source registry contains a missing or duplicate PDF source code")
        seen_codes.add(code)
        path = (row.get("file_path") or "").strip()
        is_remote = path.startswith(("https://", "http://"))
        digest = (row.get("sha256") or "").lower()
        identity_status = "remote_source" if is_remote else "tracked"
        if not is_remote and path not in tracked:
            identity_status = "missing_tracked_file"
        if not digest:
            hash_status = "missing_sha256"
        elif not SHA256_RE.fullmatch(digest):
            hash_status = "invalid_sha256"
        else:
            hash_status = "sha256_registered"

        page_evidence: dict[str, Any] | None = None
        native_document = native_by_code.get(code)
        ledger_entry = ledger_by_code.get(code)
        if native_document is not None:
            page_evidence = {
                "kind": "native_configurator_page_ledger",
                "declared_pages": native_document["pages"],
                "page_count": len(native_document["pages_ledger"]),
                "pages": [item["page"] for item in native_document["pages_ledger"]],
                "all_renders_ok": all(item.get("render_ok") is True for item in native_document["pages_ledger"]),
                "text_and_render_hashes_present": True,
                "review_status": native_page_ledger.get("review_status"),
                "visual_review_status": native_page_ledger.get("visual_review_status"),
                "page_receipt_completeness": "text_and_render_inventory",
            }
        elif code == "src_pl_spring_brochure_20260219" and spring_report_source is not None:
            page_evidence = {
                "kind": "brochure_source_to_master_reconciliation",
                "declared_pages": spring_report_source.get("pages"),
                "page_inventory_artifact": spring_brochure_report.get("scope", {}).get("brochure_page_inventory"),
                "page_receipt_completeness": "rendered_page_inventory_and_source_to_master_reconciliation",
                "semantic_reconciliation_status": spring_brochure_report.get("status"),
            }
        elif ledger_entry is not None:
            if ledger_entry.get("source_sha256", "").lower() != digest or not digest:
                raise CoverageAuditError(f"candidate-ledger source identity mismatch for {code}")
            pages = sorted(candidate_pages.get(code, set()))
            page_evidence = {
                "kind": "candidate_ledger",
                "declared_pages": ledger_entry.get("declared_pages"),
                "candidate_count": ledger_entry.get("candidate_count", 0),
                "candidate_pages": pages,
                "backend_page_counts": ledger_entry.get("backend_page_counts", {}),
                "page_receipt_completeness": "candidate_evidence_only",
            }
        elif path.startswith("PDF/Konfiguratory/"):
            configuration_code = PurePosixPath(path).stem
            page_rows = inventory_by_code.get(configuration_code, [])
            if page_rows:
                pages = sorted(int(item["page"]) for item in page_rows)
                if len(pages) != len(set(pages)):
                    raise CoverageAuditError(f"duplicate page inventory rows for {code}")
                if pages != list(range(1, len(pages) + 1)):
                    raise CoverageAuditError(f"page inventory is not a contiguous 1-based sequence for {code}")
                malformed_hashes = [
                    item for item in page_rows
                    if not SHA256_RE.fullmatch(item.get("text_sha256", ""))
                    or not SHA256_RE.fullmatch(item.get("render_sha256", ""))
                ]
                if malformed_hashes:
                    raise CoverageAuditError(f"invalid text/render digest in page inventory for {code}")
                page_evidence = {
                    "kind": "configurator_page_inventory",
                    "page_count": len(pages),
                    "pages": pages,
                    "all_renders_ok": all(item.get("render_ok", "").lower() == "true" for item in page_rows),
                    "text_hashes_present": True,
                    "render_hashes_present": True,
                    "page_receipt_completeness": "text_and_render_inventory",
                }
        source_results.append({
            "source_code": code,
            "source_type": row.get("source_type", ""),
            "document_date": row.get("document_date", ""),
            "file_path": path,
            "identity_status": identity_status,
            "hash_status": hash_status,
            "source_sha256": digest or None,
            "page_evidence": page_evidence,
            "page_evidence_status": (
                page_evidence["page_receipt_completeness"] if page_evidence else "no_standardized_page_receipt_found"
            ),
        })

    type_counts = Counter(item["source_type"] for item in source_results)
    evidence_counts = Counter(item["page_evidence_status"] for item in source_results)
    missing_hashes = [item["source_code"] for item in source_results if item["hash_status"] != "sha256_registered"]
    missing_files = [item["source_code"] for item in source_results if item["identity_status"] == "missing_tracked_file"]
    unregistered_files = sorted(tracked - {
        item["file_path"] for item in source_results if item["identity_status"] == "tracked"
    })

    return {
        "version": 1,
        "kind": "registered_pdf_source_page_evidence_coverage_audit",
        "policy": {
            "missing_candidate_is_not_proof_of_unprocessed_page": True,
            "candidate_evidence_is_not_semantic_review": True,
            "page_inventory_is_not_semantic_disposition": True,
            "no_parallel_evidence_ledger_created": True,
            "source_sha256_and_physical_page_are_identity_keys": True,
        },
        "summary": {
            "registered_pdf_sources": len(source_results),
            "source_type_counts": dict(sorted(type_counts.items())),
            "candidate_ledger_sources": sum(item["page_evidence_status"] == "candidate_evidence_only" for item in source_results),
            "configurator_page_inventory_sources": sum(item["page_evidence_status"] == "text_and_render_inventory" for item in source_results),
            "native_configurator_page_ledger_sources": len(native_by_code),
            "spring_brochure_reconciliation_sources": sum(item["page_evidence_status"] == "rendered_page_inventory_and_source_to_master_reconciliation" for item in source_results),
            "sources_without_standardized_page_receipt": sum(item["page_evidence_status"] == "no_standardized_page_receipt_found" for item in source_results),
            "missing_or_invalid_source_sha256": len(missing_hashes),
            "missing_tracked_local_files": len(missing_files),
            "tracked_pdf_files_without_source_registry_row": len(unregistered_files),
            "configurator_page_inventory_rows": len(inventory_rows),
            "configurator_page_inventory_sources_by_filename": len(inventory_by_code),
        },
        "exceptions": {
            "missing_or_invalid_source_sha256": missing_hashes,
            "missing_tracked_local_files": missing_files,
            "tracked_pdf_files_without_source_registry_row": unregistered_files,
        },
        "sources": source_results,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sources", default="data/master/sources.csv")
    parser.add_argument("--candidate-ledger", default="data/reporting/official_dacia_pdf_candidate_ledger.json")
    parser.add_argument("--page-inventory", default="data/reporting/dacia_configurator_pdf_page_inventory_20260809.csv")
    parser.add_argument("--native-page-ledger", default="project/sources/dacia-pl-configurator-native-pdf-page-ledger-20260809.json")
    parser.add_argument("--spring-brochure-report", default="data/reporting/spring_my26_brochure_full_source_to_master_reconciliation_20261125.json")
    args = parser.parse_args()
    try:
        sources_text = open(args.sources, encoding="utf-8", newline="").read()
        ledger = json.loads(open(args.candidate_ledger, encoding="utf-8").read())
        inventory_text = open(args.page_inventory, encoding="utf-8", newline="").read()
        native_page_ledger = json.loads(open(args.native_page_ledger, encoding="utf-8").read())
        spring_brochure_report = json.loads(open(args.spring_brochure_report, encoding="utf-8").read())
        tracked = subprocess.run(
            ["git", "ls-files", "--", "*.pdf", "**/*.pdf"],
            check=True, capture_output=True, text=True, encoding="utf-8",
        ).stdout.splitlines()
        result = build_coverage_audit(
            sources_text, ledger, inventory_text, tracked,
            native_page_ledger=native_page_ledger,
            spring_brochure_report=spring_brochure_report,
        )
    except (OSError, json.JSONDecodeError, subprocess.CalledProcessError, CoverageAuditError) as exc:
        print(f"PDF source coverage audit failed: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if result["summary"]["missing_tracked_local_files"]:
        print("::error::A registered local PDF source is missing from the tracked repository.")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
