#!/usr/bin/env python3
"""Deterministically triage local Ollama candidates against DKB master registries.

This is a review-only bridge. It never creates importer specs or mutates master data.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any

SHA256_RE = re.compile(r"^[0-9a-f]{64}$")


class CandidateTriageError(RuntimeError):
    """Raised when candidate, source, or master inputs violate the contract."""


def read_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise CandidateTriageError(f"cannot read JSON {path}: {exc}") from exc
    if not isinstance(value, dict):
        raise CandidateTriageError(f"{path} must contain a JSON object")
    return value


def read_csv(path: Path) -> list[dict[str, str]]:
    try:
        with path.open(encoding="utf-8-sig", newline="") as handle:
            return list(csv.DictReader(handle))
    except OSError as exc:
        raise CandidateTriageError(f"cannot read master CSV {path}: {exc}") from exc


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    try:
        with path.open("rb") as handle:
            for chunk in iter(lambda: handle.read(1024 * 1024), b""):
                digest.update(chunk)
    except OSError as exc:
        raise CandidateTriageError(f"cannot hash input {path}: {exc}") from exc
    return digest.hexdigest()


def validate_inputs(
    candidate: dict[str, Any],
    manifest: dict[str, Any],
    source_text: str,
) -> tuple[dict[str, Any], dict[str, Any]]:
    if candidate.get("kind") != "dkb_ollama_semantic_candidates":
        raise CandidateTriageError("unsupported candidate artifact kind")
    source = candidate.get("source")
    if not isinstance(source, dict):
        raise CandidateTriageError("candidate source identity is missing")
    if manifest.get("kind") != "dkb_existing_page_text_input_bundle":
        raise CandidateTriageError("unsupported page-text bundle kind")
    if manifest.get("extraction_reused") is not True or manifest.get("pdf_reextracted") is not False:
        raise CandidateTriageError("only previously extracted page text is eligible")
    if manifest.get("market") != "PL":
        raise CandidateTriageError("only Polish-market source bundles are eligible")
    source_fields = {
        "source_code": manifest.get("source_code"),
        "source_sha256": manifest.get("source_sha256"),
    }
    for key, expected in source_fields.items():
        if source.get(key) != expected:
            raise CandidateTriageError(f"candidate {key} does not match bundle manifest")
    if not isinstance(source.get("source_code"), str) or not source["source_code"].strip():
        raise CandidateTriageError("candidate source_code must be non-empty")
    if not isinstance(source.get("source_sha256"), str) or not SHA256_RE.fullmatch(source["source_sha256"]):
        raise CandidateTriageError("candidate source_sha256 must be lowercase SHA-256")
    page = source.get("page")
    if type(page) is not int or page < 1:
        raise CandidateTriageError("candidate page must be a positive physical page number")
    if page > manifest.get("page_count", 0):
        raise CandidateTriageError("candidate page is outside the manifest page count")
    if f"page-{page:02d}.txt" not in manifest.get("pages", []):
        raise CandidateTriageError("candidate page is not listed in the input bundle")
    expected_text_hash = hashlib.sha256(source_text.encode("utf-8")).hexdigest()
    if candidate.get("input_text_sha256") != expected_text_hash:
        raise CandidateTriageError("candidate input text hash does not match retained page text")
    bundle = candidate.get("input_bundle")
    if not isinstance(bundle, dict):
        raise CandidateTriageError("candidate is missing input-bundle provenance")
    if bundle.get("extraction_reused") is not True or bundle.get("pdf_reextracted") is not False:
        raise CandidateTriageError("candidate does not attest reuse of extracted page text")
    if bundle.get("origin_artifact_id") != manifest.get("origin_artifact_id"):
        raise CandidateTriageError("origin artifact ID differs from bundle manifest")
    if bundle.get("artifact_sha256") != manifest.get("artifact_sha256"):
        raise CandidateTriageError("artifact SHA-256 differs from bundle manifest")
    if not isinstance(manifest.get("artifact_sha256"), str) or not SHA256_RE.fullmatch(manifest["artifact_sha256"]):
        raise CandidateTriageError("bundle artifact SHA-256 is missing or malformed")
    if not isinstance(candidate.get("candidates"), list):
        raise CandidateTriageError("candidates must be a list")
    if candidate.get("candidate_count") != len(candidate["candidates"]):
        raise CandidateTriageError("candidate_count does not match candidate list")
    safety = candidate.get("safety")
    if not isinstance(safety, dict) or safety.get("candidate_only") is not True:
        raise CandidateTriageError("candidate artifact is not explicitly marked candidate-only")
    if safety.get("master_data_mutated") is not False:
        raise CandidateTriageError("candidate artifact does not confirm master data was untouched")
    if safety.get("source_quotes_verified_exactly") is not True or safety.get("values_verified_within_quotes") is not True:
        raise CandidateTriageError("candidate artifact is missing exact quote/value validation attestations")
    for index, item in enumerate(candidate["candidates"], start=1):
        if not isinstance(item, dict):
            raise CandidateTriageError(f"candidate {index} must be an object")
        quote = item.get("source_quote")
        value = item.get("value")
        if not isinstance(quote, str) or quote not in source_text:
            raise CandidateTriageError(f"candidate {index} quote is not in retained page text")
        if not isinstance(value, str) or not value or value not in quote:
            raise CandidateTriageError(f"candidate {index} value is not copied from its quote")
    return source, bundle


def validate_provenance_receipt(
    receipt: dict[str, Any],
    *,
    candidate: dict[str, Any],
    manifest: dict[str, Any],
    source_text: str,
) -> dict[str, Any]:
    if receipt.get("schema_version") != 1 or receipt.get("kind") != "dkb_verified_source_text_artifact_receipt":
        raise CandidateTriageError("unsupported verified input-artifact receipt kind")
    if receipt.get("repository") != "xbodzio7/Dacia-Knowledge-Base":
        raise CandidateTriageError("provenance receipt belongs to a different repository")
    recorded_hash = receipt.get("receipt_sha256")
    if not isinstance(recorded_hash, str) or not SHA256_RE.fullmatch(recorded_hash):
        raise CandidateTriageError("provenance receipt SHA-256 is missing or malformed")
    canonical_receipt = dict(receipt)
    canonical_receipt.pop("receipt_sha256", None)
    canonical_bytes = json.dumps(
        canonical_receipt, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    if hashlib.sha256(canonical_bytes).hexdigest() != recorded_hash:
        raise CandidateTriageError("provenance receipt SHA-256 integrity check failed")

    verification = receipt.get("verification")
    required_verifications = (
        "origin_run_completed_successfully",
        "origin_run_on_main",
        "artifact_belongs_to_exact_run",
        "downloaded_zip_matches_github_api_sha256",
        "zip_paths_safe_and_unique",
        "capture_manifest_matches_registered_source",
        "all_retained_page_text_files_present_and_hashed",
    )
    if not isinstance(verification, dict) or any(verification.get(key) is not True for key in required_verifications):
        raise CandidateTriageError("provenance receipt is missing required successful verification attestations")

    expected_fields = {
        "source_code": manifest.get("source_code"),
        "source_sha256": manifest.get("source_sha256"),
        "source_path": manifest.get("source_path"),
        "document_date": manifest.get("document_date"),
        "market": manifest.get("market"),
        "page_count": manifest.get("page_count"),
    }
    for key, expected in expected_fields.items():
        if receipt.get(key) != expected:
            raise CandidateTriageError(f"provenance receipt {key} does not match input bundle manifest")
    if str(receipt.get("origin_artifact_id")) != str(manifest.get("origin_artifact_id")):
        raise CandidateTriageError("provenance receipt artifact ID does not match input bundle manifest")
    artifact_digest = receipt.get("origin_artifact_digest")
    if artifact_digest != f"sha256:{manifest.get('artifact_sha256', '')}":
        raise CandidateTriageError("provenance receipt artifact digest does not match input bundle manifest")
    if not isinstance(receipt.get("origin_workflow_run_id"), int) or receipt["origin_workflow_run_id"] < 1:
        raise CandidateTriageError("provenance receipt origin workflow run ID is invalid")
    if not isinstance(receipt.get("origin_workflow_run_sha"), str) or not re.fullmatch(r"[0-9a-f]{40}", receipt["origin_workflow_run_sha"]):
        raise CandidateTriageError("provenance receipt origin workflow run SHA is invalid")

    page = candidate["source"]["page"]
    page_name = f"page-{page:02d}.txt"
    page_entries = receipt.get("page_text_files")
    if not isinstance(page_entries, list) or len(page_entries) != receipt.get("page_count"):
        raise CandidateTriageError("provenance receipt page-text inventory is incomplete")
    matches = [entry for entry in page_entries if isinstance(entry, dict) and entry.get("file") == page_name]
    if len(matches) != 1:
        raise CandidateTriageError(f"provenance receipt does not uniquely record {page_name}")
    page_entry = matches[0]
    text_bytes = source_text.encode("utf-8")
    text_hash = hashlib.sha256(text_bytes).hexdigest()
    if page_entry.get("sha256") != text_hash or candidate.get("input_text_sha256") != text_hash:
        raise CandidateTriageError("local page text hash does not match verified provenance receipt")
    if page_entry.get("size_bytes") != len(text_bytes):
        raise CandidateTriageError("local page text byte size does not match verified provenance receipt")
    return {
        "receipt_sha256": recorded_hash,
        "origin_workflow_run_id": receipt["origin_workflow_run_id"],
        "origin_artifact_id": receipt["origin_artifact_id"],
        "origin_artifact_digest": artifact_digest,
        "page_text_sha256": text_hash,
    }


def normalize_label(value: str) -> str:
    return " ".join(value.casefold().split())


def classify_candidate(
    item: dict[str, Any],
    *,
    source_code: str,
    source_sha256: str,
    page: int,
    attributes: list[dict[str, str]],
    configurations: list[dict[str, str]],
    source_configurations: list[dict[str, str]],
    values: list[dict[str, str]],
) -> dict[str, Any]:
    label = normalize_label(item["field_label"])
    attribute_matches = [
        row for row in attributes
        if row.get("status") == "active"
        and label in {normalize_label(row.get("code", "")), normalize_label(row.get("name", ""))}
    ]
    linked = sorted({
        row.get("configuration_code", "")
        for row in source_configurations
        if row.get("source_code") == source_code
        and row.get("relationship") == "documents"
        and row.get("configuration_code")
    })
    base = {
        "candidate_id": item.get("candidate_id", ""),
        "field_label": item["field_label"],
        "value": item["value"],
        "candidate_kind": item["candidate_kind"],
        "source_quote": item["source_quote"],
        "source_code": source_code,
        "source_sha256": source_sha256,
        "physical_page": page,
        "mapping_policy": "exact_attribute_code_or_name_only",
        "master_data_mutated": False,
        "import_spec_created": False,
    }
    if len(attribute_matches) != 1:
        base.update({
            "status": "needs_attribute_review" if not attribute_matches else "ambiguous_attribute",
            "attribute_candidates": [row.get("code", "") for row in attribute_matches],
            "configuration_candidates": linked,
        })
        return base
    attribute = attribute_matches[0]
    base["attribute_code"] = attribute["code"]
    if len(linked) != 1:
        base.update({
            "status": "needs_configuration_review",
            "configuration_candidates": linked,
        })
        return base
    configuration_code = linked[0]
    if not any(row.get("code") == configuration_code and row.get("status") == "active" for row in configurations):
        base.update({"status": "configuration_not_active", "configuration_code": configuration_code})
        return base
    base["configuration_code"] = configuration_code
    same_key = [
        row for row in values
        if row.get("configuration_code") == configuration_code
        and row.get("attribute_code") == attribute["code"]
        and row.get("source_code") == source_code
    ]
    if same_key:
        same_value = [row for row in same_key if row.get("value") == item["value"]]
        base.update({
            "status": "already_present" if same_value else "existing_value_conflict",
            "existing_row_ids": [row.get("id", "") for row in same_key],
        })
        return base
    base["status"] = "mapped_needs_human_review"
    base["attribute_contract"] = {
        "data_type": attribute.get("data_type", ""),
        "unit": attribute.get("unit", ""),
        "category": attribute.get("category", ""),
    }
    return base


def build_report(
    candidate: dict[str, Any],
    manifest: dict[str, Any],
    source_text: str,
    master_dir: Path,
    provenance_receipt: dict[str, Any] | None = None,
) -> dict[str, Any]:
    source, bundle = validate_inputs(candidate, manifest, source_text)
    provenance = (
        validate_provenance_receipt(
            provenance_receipt, candidate=candidate, manifest=manifest, source_text=source_text
        )
        if provenance_receipt is not None else None
    )
    source_code = source["source_code"]
    source_sha = source["source_sha256"]
    source_rows = read_csv(master_dir / "sources.csv")
    registered = [row for row in source_rows if row.get("code") == source_code]
    if len(registered) != 1:
        raise CandidateTriageError("source code is not uniquely registered in master sources")
    registered_source = registered[0]
    expected_source = {
        "sha256": source_sha,
        "file_path": manifest.get("source_path"),
        "document_date": manifest.get("document_date"),
        "market": manifest.get("market"),
    }
    for field, expected in expected_source.items():
        if registered_source.get(field) != expected:
            raise CandidateTriageError(f"bundle {field} does not match registered master source")
    page = source["page"]
    attributes = read_csv(master_dir / "attributes.csv")
    configurations = read_csv(master_dir / "configurations.csv")
    source_configurations = read_csv(master_dir / "source_configurations.csv")
    values = read_csv(master_dir / "configuration_attribute_values.csv")
    decisions = [
        classify_candidate(
            item,
            source_code=source_code,
            source_sha256=source_sha,
            page=page,
            attributes=attributes,
            configurations=configurations,
            source_configurations=source_configurations,
            values=values,
        )
        for item in candidate["candidates"]
    ]
    counts: dict[str, int] = {}
    for item in decisions:
        counts[item["status"]] = counts.get(item["status"], 0) + 1
    return {
        "schema_version": 1,
        "kind": "dkb_ollama_candidate_canonical_triage",
        "source": {
            "source_code": source_code,
            "source_sha256": source_sha,
            "source_path": manifest["source_path"],
            "document_date": manifest["document_date"],
            "market": manifest["market"],
            "physical_page": page,
            "input_text_sha256": candidate["input_text_sha256"],
        },
        "input_bundle": {
            "origin_artifact_id": bundle["origin_artifact_id"],
            "artifact_sha256": bundle["artifact_sha256"],
            "artifact_provenance": (
                "github_api_archive_digest_and_page_text_verified"
                if provenance is not None else "declared_only_not_independently_verified"
            ),
            "provenance_receipt_sha256": provenance["receipt_sha256"] if provenance is not None else None,
            "verified_origin_workflow_run_id": provenance["origin_workflow_run_id"] if provenance is not None else None,
            "verified_page_text_sha256": provenance["page_text_sha256"] if provenance is not None else None,
            "extraction_reused": True,
            "pdf_reextracted": False,
        },
        "summary": {
            "candidate_count": len(decisions),
            "status_counts": counts,
            "importable_count": 0,
        },
        "decisions": decisions,
        "safety": {
            "review_only": True,
            "human_review_required": True,
            "artifact_provenance_verified": provenance is not None,
            "import_plan_created": False,
            "import_spec_created": False,
            "master_data_mutated": False,
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--page-text", type=Path, required=True)
    parser.add_argument("--master-dir", type=Path, default=Path("data/master"))
    parser.add_argument("--provenance-receipt", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        candidate = read_json(args.candidate)
        manifest = read_json(args.manifest)
        source_text = args.page_text.read_text(encoding="utf-8")
        receipt = None
        if args.provenance_receipt:
            receipt_path = args.provenance_receipt.resolve()
            canonical_receipt_dir = (
                Path(__file__).resolve().parents[1] / "data/source_intake/verified_input_bundle_receipts"
            ).resolve()
            if canonical_receipt_dir not in receipt_path.parents:
                raise CandidateTriageError(
                    "provenance receipt must be read from the canonical repository receipt directory"
                )
            receipt = read_json(receipt_path)
        report = build_report(candidate, manifest, source_text, args.master_dir, receipt)
        with args.output.open("x", encoding="utf-8", newline="\n") as handle:
            json.dump(report, handle, ensure_ascii=False, indent=2)
            handle.write("\n")
    except (CandidateTriageError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    print(json.dumps({
        "status": "review_report_created",
        "output": args.output.as_posix(),
        "candidate_count": report["summary"]["candidate_count"],
        "status_counts": report["summary"]["status_counts"],
        "importable_count": 0,
        "artifact_provenance_verified": report["safety"]["artifact_provenance_verified"],
        "master_data_mutated": False,
    }, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
