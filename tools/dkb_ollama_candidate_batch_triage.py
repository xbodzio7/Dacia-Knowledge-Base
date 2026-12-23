#!/usr/bin/env python3
"""Run provenance-bound, review-only canonical triage over existing page candidates."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

from dkb_ae_artifact_provenance import (
    validate_receipt_page_text,
    validate_receipt_source_identity,
)
from dkb_ollama_candidate_canonical_triage import (
    CandidateTriageError,
    build_report,
    load_verified_source_text_receipt,
    read_json,
)

PAGE_RE = re.compile(r"^page-(\d{2})\.candidates\.json$")


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def summarize_reports(reports: list[dict[str, Any]]) -> dict[str, Any]:
    counts: Counter[str] = Counter()
    domain_counts: Counter[str] = Counter()
    total = 0
    for report in reports:
        summary = report["summary"]
        total += summary["candidate_count"]
        counts.update(summary["status_counts"])
        domain_counts.update(summary.get("candidate_domain_counts", {}))
    return {
        "candidate_count": total,
        "status_counts": dict(sorted(counts.items())),
        "candidate_domain_counts": dict(sorted(domain_counts.items())),
        "importable_count": 0,
        "master_data_mutated": False,
        "import_spec_created": False,
        "human_review_required": True,
    }


def write_json(path: Path, payload: dict[str, Any]) -> None:
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--candidate-dir", type=Path, default=Path("candidates"))
    parser.add_argument("--output-dir", type=Path, default=Path("triage-reports"))
    parser.add_argument("--manifest", type=Path, default=Path("input/manifest.json"))
    parser.add_argument(
        "--page-text-dir", type=Path, default=Path("input/page-text")
    )
    parser.add_argument(
        "--master-dir", type=Path, default=Path("data/master")
    )
    parser.add_argument(
        "--provenance-receipt",
        type=Path,
        default=Path("data/source_intake/verified_input_bundle_receipts/"
                     "striker_my26_20261102_artifact_14963738199.json"),
    )
    args = parser.parse_args()
    root = args.root.resolve()

    def rooted(path: Path) -> Path:
        resolved = (root / path).resolve()
        if not resolved.is_relative_to(root):
            raise CandidateTriageError(f"path escapes package root: {path}")
        return resolved

    try:
        candidate_dir = rooted(args.candidate_dir)
        output_dir = rooted(args.output_dir)
        manifest_path = rooted(args.manifest)
        page_text_dir = rooted(args.page_text_dir)
        master_dir = rooted(args.master_dir)
        receipt_path = rooted(args.provenance_receipt)
        manifest = read_json(manifest_path)
        receipt = load_verified_source_text_receipt(root, receipt_path)
        validate_receipt_source_identity(
            receipt,
            source_code=manifest.get("source_code"),
            source_sha256=manifest.get("source_sha256"),
            source_path=manifest.get("source_path"),
            document_date=manifest.get("document_date"),
            market=manifest.get("market"),
            page_count=manifest.get("page_count"),
            origin_artifact_id=manifest.get("origin_artifact_id"),
            artifact_sha256=manifest.get("artifact_sha256"),
        )
        receipt_pages = receipt.get("page_text_files", [])
        if len(receipt_pages) != manifest.get("page_count"):
            raise CandidateTriageError("receipt page count does not match manifest")
        page_texts: dict[int, str] = {}
        for entry in receipt_pages:
            number_match = re.fullmatch(r"page-(\d{2})\.txt", entry.get("file", ""))
            if not number_match:
                raise CandidateTriageError("unsafe page filename in provenance receipt")
            number = int(number_match.group(1))
            text_path = rooted(args.page_text_dir / entry["file"])
            raw = text_path.read_bytes()
            if len(raw) != entry["size_bytes"] or sha256_bytes(raw) != entry["sha256"]:
                raise CandidateTriageError(f"page text does not match verified receipt: {entry['file']}")
            validate_receipt_page_text(receipt, page_number=number, page_text=raw)
            page_texts[number] = raw.decode("utf-8")

        candidate_files: dict[int, Path] = {}
        for path in sorted(candidate_dir.glob("page-*.candidates.json")):
            if path.is_symlink() or not path.resolve().is_relative_to(root):
                raise CandidateTriageError(f"candidate file is a symlink or escapes package root: {path.name}")
            match = PAGE_RE.fullmatch(path.name)
            if not match:
                raise CandidateTriageError(f"unexpected candidate filename: {path.name}")
            number = int(match.group(1))
            if number in candidate_files:
                raise CandidateTriageError(f"duplicate candidate file for page {number}")
            if number not in page_texts or not page_texts[number].strip():
                raise CandidateTriageError(f"candidate file supplied for empty/unregistered page {number}")
            candidate_files[number] = path
        expected_nonempty = {number for number, text in page_texts.items() if text.strip()}
        if set(candidate_files) != expected_nonempty:
            missing = sorted(expected_nonempty - set(candidate_files))
            raise CandidateTriageError(f"candidate files missing for non-empty pages: {missing}")
        output_dir.mkdir(parents=True, exist_ok=True)
        page_reports: list[dict[str, Any]] = []
        page_summaries: list[dict[str, Any]] = []
        for number, candidate_path in sorted(candidate_files.items()):
            candidate_bytes = candidate_path.read_bytes()
            candidate_hash = sha256_bytes(candidate_bytes)
            candidate = read_json(candidate_path)
            report = build_report(
                candidate, manifest, page_texts[number], master_dir, receipt
            )
            if report["source"]["physical_page"] != number:
                raise CandidateTriageError(f"candidate file page does not match its contents: {candidate_path.name}")
            output_path = output_dir / f"page-{number:02d}.triage.json"
            wrapped = {
                "input_candidate_sha256": candidate_hash,
                "report": report,
            }
            write_json(output_path, wrapped)
            page_reports.append(report)
            page_summaries.append({
                "page": number,
                "candidate_count": report["summary"]["candidate_count"],
                "status_counts": report["summary"]["status_counts"],
                "report": output_path.relative_to(root).as_posix(),
                "input_candidate_sha256": candidate_hash,
            })
        summary = {
            "schema_version": 1,
            "kind": "dkb_ollama_candidate_batch_triage",
            "source_code": manifest["source_code"],
            "source_sha256": manifest["source_sha256"],
            "document_date": manifest["document_date"],
            "page_count": manifest["page_count"],
            "pages": page_summaries,
            "summary": summarize_reports(page_reports),
            "provenance": {
                "verified": True,
                "receipt_sha256": receipt["receipt_sha256"],
                "origin_artifact_id": receipt["origin_artifact_id"],
                "origin_artifact_digest": receipt["origin_artifact_digest"],
                "pdf_reextracted": False,
            },
            "safety": {
                "review_only": True,
                "human_review_required": True,
                "importable_count": 0,
                "import_spec_created": False,
                "master_data_mutated": False,
            },
        }
        write_json(output_dir / "summary.json", summary)
    except (CandidateTriageError, OSError, ValueError, KeyError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    print(json.dumps({
        "status": "canonical_triage_completed",
        "candidate_count": summary["summary"]["candidate_count"],
        "status_counts": summary["summary"]["status_counts"],
        "pages_processed": len(page_summaries),
        "provenance_verified": summary["provenance"]["verified"],
        "importable_count": 0,
        "master_data_mutated": False,
        "summary": "triage-reports/summary.json",
    }, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
