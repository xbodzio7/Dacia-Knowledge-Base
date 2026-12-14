#!/usr/bin/env python3
"""Validate the conservative documentary evidence index for registered PDF sources."""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path
from typing import Any

SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
ALLOWED_EVIDENCE_CLASSES = {
    "source_gap_review_and_import_history",
    "page_by_page_review_claim",
    "portfolio_gap_disposition",
    "source_linked_import_history",
    "source_linked_import_and_review",
    "source_gap_spec_and_import",
    "explicit_page_inventory_reviewed",
    "documentary_full_document_review_claim",
    "explicit_full_page_review_inventory",
    "page_text_hash_inventory",
    "page_operation_receipt",
}


class DocumentaryLedgerError(ValueError):
    """Raised when documentary evidence identity or classification is unsafe."""


def validate_ledger(
    ledger: dict[str, Any],
    source_csv: str,
    repository_root: Path,
) -> dict[str, int]:
    if ledger.get("version") != 1 or ledger.get("kind") != "pdf_source_documentary_evidence_ledger":
        raise DocumentaryLedgerError("unsupported documentary ledger contract")
    sources = ledger.get("sources")
    if not isinstance(sources, list) or not sources:
        raise DocumentaryLedgerError("ledger sources must be a non-empty array")

    try:
        registry = list(csv.DictReader(source_csv.splitlines()))
    except csv.Error as exc:
        raise DocumentaryLedgerError(f"source registry CSV is invalid: {exc}") from exc
    registry_by_code = {
        row.get("code", ""): row
        for row in registry
        if (row.get("file_path") or "").lower().split("?", 1)[0].endswith(".pdf")
    }
    if not registry_by_code:
        raise DocumentaryLedgerError("source registry has no PDF records")

    scope = ledger.get("scope")
    if not isinstance(scope, dict) or scope.get("basis") != "no_standardized_page_receipt_source_codes":
        raise DocumentaryLedgerError("ledger source scope is missing or unsupported")
    scope_codes = scope.get("source_codes")
    if (
        not isinstance(scope_codes, list)
        or not scope_codes
        or any(not isinstance(code, str) or not code for code in scope_codes)
        or len(scope_codes) != len(set(scope_codes))
        or scope.get("source_count") != len(scope_codes)
    ):
        raise DocumentaryLedgerError("ledger source scope codes are invalid")

    seen: set[str] = set()
    explicit_page_lists = 0
    text_hash_inventories = 0
    render_hash_inventories = 0
    missing_hashes: list[str] = []
    entries_with_source_page_references = 0
    source_page_reference_records = 0
    entries_with_page_operation_receipts = 0
    for item in sources:
        if not isinstance(item, dict):
            raise DocumentaryLedgerError("source ledger entry must be an object")
        code = item.get("source_code")
        if not isinstance(code, str) or not code or code in seen:
            raise DocumentaryLedgerError("ledger has a missing or duplicate source_code")
        seen.add(code)
        registry_row = registry_by_code.get(code)
        if registry_row is None:
            raise DocumentaryLedgerError(f"ledger source is absent from source registry: {code}")
        expected_sha = (registry_row.get("sha256") or "").lower() or None
        actual_sha = item.get("source_sha256")
        if actual_sha != expected_sha:
            raise DocumentaryLedgerError(f"source SHA-256 identity mismatch for {code}")
        if actual_sha is not None and not SHA256_RE.fullmatch(actual_sha):
            raise DocumentaryLedgerError(f"invalid source SHA-256 for {code}")
        if actual_sha is None:
            missing_hashes.append(code)
        if item.get("file_path") != registry_row.get("file_path"):
            raise DocumentaryLedgerError(f"source path identity mismatch for {code}")
        evidence_class = item.get("evidence_class")
        if evidence_class not in ALLOWED_EVIDENCE_CLASSES:
            raise DocumentaryLedgerError(f"unsupported evidence class for {code}")
        artifacts = item.get("artifacts")
        if not isinstance(artifacts, list) or not artifacts:
            raise DocumentaryLedgerError(f"evidence artifacts missing for {code}")
        for artifact in artifacts:
            if not isinstance(artifact, str) or not artifact or not (repository_root / artifact).is_file():
                raise DocumentaryLedgerError(f"referenced evidence artifact is missing for {code}: {artifact}")
        pages = item.get("declared_reviewed_pages")
        if pages is not None:
            if (
                not isinstance(pages, list)
                or not pages
                or any(not isinstance(page, int) or isinstance(page, bool) or page < 1 for page in pages)
                or pages != sorted(set(pages))
            ):
                raise DocumentaryLedgerError(f"invalid declared reviewed page list for {code}")
            explicit_page_lists += 1
        page_references = item.get("source_page_references")
        if page_references is not None:
            if not isinstance(page_references, list) or not page_references:
                raise DocumentaryLedgerError(f"invalid source page references for {code}")
            seen_references: set[tuple[int, str, tuple[str, ...]]] = set()
            for reference in page_references:
                if not isinstance(reference, dict):
                    raise DocumentaryLedgerError(f"invalid source page reference for {code}")
                page = reference.get("page")
                if not isinstance(page, int) or isinstance(page, bool) or page < 1:
                    raise DocumentaryLedgerError(f"invalid source page number for {code}")
                reference_type = reference.get("reference_type")
                if reference_type not in {
                    "gap_review_page",
                    "import_spec_page",
                    "imported_observation_page",
                    "page_inventory_reference",
                }:
                    raise DocumentaryLedgerError(f"invalid source page reference type for {code}")
                reference_artifacts = reference.get("artifacts")
                if (
                    not isinstance(reference_artifacts, list)
                    or not reference_artifacts
                    or any(
                        not isinstance(path, str)
                        or not path
                        or path not in artifacts
                        for path in reference_artifacts
                    )
                ):
                    raise DocumentaryLedgerError(f"source page reference artifact is not declared for {code}")
                notes = reference.get("notes")
                if not isinstance(notes, str) or not notes.strip():
                    raise DocumentaryLedgerError(f"source page reference notes are missing for {code}")
                key = (page, reference_type, tuple(sorted(reference_artifacts)))
                if key in seen_references:
                    raise DocumentaryLedgerError(f"duplicate source page reference for {code}")
                seen_references.add(key)
            source_page_reference_records += len(page_references)
            entries_with_source_page_references += 1
        receipt_paths = item.get("page_operation_receipts")
        if receipt_paths is not None:
            if not isinstance(receipt_paths, list) or not receipt_paths:
                raise DocumentaryLedgerError(f"invalid page operation receipts for {code}")
            for receipt_path in receipt_paths:
                if not isinstance(receipt_path, str) or not receipt_path or receipt_path not in artifacts:
                    raise DocumentaryLedgerError(f"page operation receipt artifact is not declared for {code}")
                try:
                    receipt = json.loads((repository_root / receipt_path).read_text(encoding="utf-8"))
                except (OSError, json.JSONDecodeError) as exc:
                    raise DocumentaryLedgerError(f"page operation receipt cannot be read for {code}: {receipt_path}") from exc
                if receipt.get("version") != 1 or receipt.get("kind") != "pdf_page_operation_receipt" or receipt.get("receipt_status") != "verified_from_retained_workflow_artifact":
                    raise DocumentaryLedgerError(f"unsupported page operation receipt contract for {code}")
                receipt_source = receipt.get("source")
                if not isinstance(receipt_source, dict) or receipt_source.get("source_code") != code or receipt_source.get("sha256") != actual_sha or receipt_source.get("file_path") != item.get("file_path"):
                    raise DocumentaryLedgerError(f"page operation receipt source identity mismatch for {code}")
                page_count = receipt_source.get("page_count")
                operation = receipt.get("operation")
                outputs = operation.get("outputs") if isinstance(operation, dict) else None
                output_pages = outputs.get("pages") if isinstance(outputs, dict) else None
                if not isinstance(page_count, int) or isinstance(page_count, bool) or page_count < 1 or not isinstance(output_pages, list) or len(output_pages) != page_count:
                    raise DocumentaryLedgerError(f"page operation receipt page inventory is invalid for {code}")
                for expected_page, output_page in enumerate(output_pages, start=1):
                    if not isinstance(output_page, dict) or output_page.get("page") != expected_page or not isinstance(output_page.get("text_file"), str) or not isinstance(output_page.get("render_file"), str) or not isinstance(output_page.get("text_sha256"), str) or not SHA256_RE.fullmatch(output_page["text_sha256"]) or not isinstance(output_page.get("render_sha256"), str) or not SHA256_RE.fullmatch(output_page["render_sha256"]):
                        raise DocumentaryLedgerError(f"page operation receipt output hashes or page sequence are invalid for {code}")
                execution = receipt.get("execution")
                artifact = execution.get("artifact") if isinstance(execution, dict) else None
                if not isinstance(execution, dict) or not isinstance(execution.get("workflow_run_id"), int) or not isinstance(execution.get("workflow_job_id"), int) or not isinstance(artifact, dict) or not isinstance(artifact.get("id"), int) or not isinstance(artifact.get("zip_sha256"), str) or not SHA256_RE.fullmatch(artifact["zip_sha256"]) or artifact.get("archive_status") != "not_archived_in_repository":
                    raise DocumentaryLedgerError(f"page operation receipt execution or retention metadata is invalid for {code}")
                verification = receipt.get("verification")
                if not isinstance(verification, dict) or verification.get("source_pdf_sha256_matches_registry") is not True or verification.get("all_pages_have_text_and_render_hashes") is not True or verification.get("outputs_permanently_archived") is not False:
                    raise DocumentaryLedgerError(f"page operation receipt verification or retention boundary is invalid for {code}")
            entries_with_page_operation_receipts += 1
        for field, counter in (
            ("page_text_hashes", "text"),
            ("page_render_hashes", "render"),
        ):
            value = item.get(field)
            if value not in (None, True, False):
                raise DocumentaryLedgerError(f"invalid {field} flag for {code}")
            if value is True:
                if counter == "text":
                    text_hash_inventories += 1
                else:
                    render_hash_inventories += 1

    if seen != set(scope_codes):
        missing = sorted(set(scope_codes) - seen)
        unexpected = sorted(seen - set(scope_codes))
        details = []
        if missing:
            details.append("missing=" + ", ".join(missing))
        if unexpected:
            details.append("out_of_scope=" + ", ".join(unexpected))
        raise DocumentaryLedgerError("ledger entries do not match declared source scope: " + "; ".join(details))
    return {
        "registered_pdf_sources": len(registry_by_code),
        "scoped_pdf_sources": len(scope_codes),
        "ledger_entries": len(sources),
        "entries_with_explicit_page_lists": explicit_page_lists,
        "entries_with_page_text_hashes": text_hash_inventories,
        "entries_with_page_render_hashes": render_hash_inventories,
        "entries_with_source_page_references": entries_with_source_page_references,
        "source_page_reference_records": source_page_reference_records,
        "entries_with_page_operation_receipts": entries_with_page_operation_receipts,
        "sources_without_sha256": len(missing_hashes),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ledger", type=Path, default=Path("data/reporting/pdf_source_documentary_evidence_ledger_20261213_001.json"))
    parser.add_argument("--sources", type=Path, default=Path("data/master/sources.csv"))
    parser.add_argument("--root", type=Path, default=Path("."))
    args = parser.parse_args()
    try:
        ledger = json.loads((args.root / args.ledger).read_text(encoding="utf-8"))
        source_csv = (args.root / args.sources).read_text(encoding="utf-8")
        summary = validate_ledger(ledger, source_csv, args.root)
    except (OSError, json.JSONDecodeError, DocumentaryLedgerError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    print("PASS: " + json.dumps(summary, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
