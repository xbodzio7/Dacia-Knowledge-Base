#!/usr/bin/env python3
"""Deterministically triage local Ollama candidates against DKB master registries.

This is a review-only bridge. It never creates importer specs or mutates master data.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
from decimal import Decimal, InvalidOperation
import json
import re
import sys
import unicodedata
from pathlib import Path
from typing import Any

from dkb_ae_artifact_provenance import (
    ProvenanceReceiptError,
    load_verified_source_text_receipt,
    validate_receipt_page_text,
    validate_receipt_payload,
    validate_receipt_source_identity,
)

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
    try:
        validated = validate_receipt_payload(receipt)
        validate_receipt_source_identity(
            validated,
            source_code=manifest.get("source_code"),
            source_sha256=manifest.get("source_sha256"),
            source_path=manifest.get("source_path"),
            document_date=manifest.get("document_date"),
            market=manifest.get("market"),
            page_count=manifest.get("page_count"),
            origin_artifact_id=manifest.get("origin_artifact_id"),
            artifact_sha256=manifest.get("artifact_sha256"),
        )
        page_number = candidate["source"]["page"]
        page_entry = validate_receipt_page_text(
            validated,
            page_number=page_number,
            page_text=source_text.encode("utf-8"),
        )
        if candidate.get("input_text_sha256") != page_entry["sha256"]:
            raise ProvenanceReceiptError(
                "local page text hash does not match verified provenance receipt"
            )
    except ProvenanceReceiptError as exc:
        raise CandidateTriageError(str(exc)) from exc
    return {
        "receipt_sha256": validated["receipt_sha256"],
        "origin_workflow_run_id": validated["origin_workflow_run_id"],
        "origin_artifact_id": validated["origin_artifact_id"],
        "origin_artifact_digest": validated["origin_artifact_digest"],
        "page_text_sha256": page_entry["sha256"],
    }


def normalize_label(value: str) -> str:
    """Normalize Unicode spelling/punctuation without fuzzy or token-subset matching."""
    decomposed = unicodedata.normalize("NFKD", value.casefold())
    without_marks = "".join(char for char in decomposed if not unicodedata.combining(char))
    return " ".join(re.sub(r"[^a-z0-9]+", " ", without_marks).split())


def load_code_aliases(master_dir: Path, attributes: list[dict[str, str]]) -> dict[str, str]:
    """Load the canonical legacy-code registry; missing snapshots remain backward compatible."""
    path = master_dir / "attribute_aliases.csv"
    if not path.is_file():
        return {}
    rows = read_csv(path)
    active_codes = {row.get("code", "") for row in attributes if row.get("status") == "active"}
    aliases: dict[str, str] = {}
    for number, row in enumerate(rows, start=2):
        alias = row.get("alias_code", "")
        canonical = row.get("canonical_code", "")
        if not alias or not canonical or row.get("status") != "read_legacy_only":
            raise CandidateTriageError(f"invalid attribute alias registry row {number}")
        if alias in aliases or alias == canonical:
            raise CandidateTriageError(f"duplicate or self-referential attribute alias at row {number}")
        if alias not in active_codes or canonical not in active_codes:
            raise CandidateTriageError(f"attribute alias row {number} references an inactive/unknown code")
        aliases[alias] = canonical
    if any(canonical in aliases for canonical in aliases.values()):
        raise CandidateTriageError("attribute alias chains are not allowed")
    return aliases


def load_label_aliases(
    master_dir: Path, source_code: str, attributes: list[dict[str, str]]
) -> dict[str, str]:
    """Load exact, source-scoped Polish/English display-label aliases."""
    path = master_dir.parent / "source_intake" / "attribute_label_aliases.csv"
    if not path.is_file():
        return {}
    active_codes = {row.get("code", "") for row in attributes if row.get("status") == "active"}
    aliases: dict[str, str] = {}
    for number, row in enumerate(read_csv(path), start=2):
        if row.get("status") != "verified":
            raise CandidateTriageError(f"unverified attribute label alias at row {number}")
        alias_source = row.get("source_code", "")
        label = normalize_label(row.get("field_label", ""))
        code = row.get("attribute_code", "")
        if not alias_source or not label or code not in active_codes:
            raise CandidateTriageError(f"invalid attribute label alias at row {number}")
        if alias_source != source_code:
            continue
        if label in aliases and aliases[label] != code:
            raise CandidateTriageError(f"ambiguous attribute label alias at row {number}")
        aliases[label] = code
    return aliases


def normalize_scalar_value(value: str, data_type: str) -> str:
    """Compare only unambiguous single numeric scalars across decimal/thousands notation."""
    if data_type not in {"integer", "decimal"}:
        return normalize_label(value)
    compact = re.sub(r"(?<=[0-9])\s(?=[0-9])", "", value.strip())
    numbers = re.findall(r"[0-9]+(?:[.,][0-9]+)?", compact)
    if len(numbers) != 1:
        return normalize_label(value)
    try:
        return str(Decimal(numbers[0].replace(",", ".")).normalize())
    except InvalidOperation:
        return normalize_label(value)


def values_match(left: str, right: str, data_type: str) -> bool:
    return normalize_scalar_value(left, data_type) == normalize_scalar_value(right, data_type)

def classify_candidate_domain(item: dict[str, Any]) -> str:
    """Classify by the candidate label and, for generic prices, only nearby quote context."""
    label = normalize_label(item.get("field_label", ""))
    kind = item.get("candidate_kind", "")
    if any(term in label for term in ("gwaranc", "okres ochron", "warunki ochron", "warranty")):
        return "warranty"
    if any(term in label for term in ("najem", "leasing", "rata", "oplata wstepna", "limit przebiegu")):
        return "leasing_finance"
    if any(term in label for term in ("czas promocj", "okres promocj", "rabat")):
        return "promotion"
    if label in {"price"} and kind == "price":
        quote = str(item.get("source_quote", ""))
        value = str(item.get("value", ""))
        position = quote.casefold().find(value.casefold()) if value else -1
        if position >= 0:
            nearby = normalize_label(quote[max(0, position - 100):position + len(value) + 100])
            if any(term in nearby for term in ("najm", "leasing", "rata", "oplata wstepna", "mobilize", "mfs")):
                return "leasing_finance"
        return "catalogue_pricing"
    if label in {"technical specification", "availability", "equipment"}:
        return "commercial_availability" if kind == "availability" else "unclassified"
    return {
        "technical_specification": "technical",
        "equipment": "equipment",
        "availability": "commercial_availability",
        "price": "catalogue_pricing",
        "other": "unclassified",
    }.get(kind, "unclassified")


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
    attribute_aliases: dict[str, str] | None = None,
    attribute_label_aliases: dict[str, str] | None = None,
) -> dict[str, Any]:
    label = normalize_label(item["field_label"])
    attribute_aliases = attribute_aliases or {}
    attribute_label_aliases = attribute_label_aliases or {}
    matched_label_alias_code = attribute_label_aliases.get(label)
    attribute_matches = [
        row for row in attributes
        if row.get("status") == "active"
        and label in {normalize_label(row.get("code", "")), normalize_label(row.get("name", ""))}
    ]
    matched_legacy_aliases = [
        alias for alias in attribute_aliases
        if normalize_label(alias) == label
    ]
    if matched_label_alias_code:
        attribute_matches = [row for row in attributes if row.get("status") == "active" and row.get("code") == matched_label_alias_code]
    elif matched_legacy_aliases:
        canonical_codes = {attribute_aliases[alias] for alias in matched_legacy_aliases}
        attribute_matches = [row for row in attributes if row.get("status") == "active" and row.get("code") in canonical_codes]
    linked = sorted({
        row.get("configuration_code", "")
        for row in source_configurations
        if row.get("source_code") == source_code
        and row.get("relationship") == "documents"
        and row.get("configuration_code")
    })
    candidate_domain = classify_candidate_domain(item)
    if candidate_domain == "technical" and len(attribute_matches) == 1 and attribute_matches[0].get("data_type") == "boolean":
        candidate_domain = "equipment"
    base = {
        "candidate_id": item.get("candidate_id", ""),
        "field_label": item["field_label"],
        "value": item["value"],
        "candidate_kind": item["candidate_kind"],
        "candidate_domain": candidate_domain,
        "source_quote": item["source_quote"],
        "source_code": source_code,
        "source_sha256": source_sha256,
        "physical_page": page,
        "mapping_policy": "exact_normalized_label_or_registered_code_or_source_label_alias_only",
        "master_data_mutated": False,
        "import_spec_created": False,
    }
    if candidate_domain in {"catalogue_pricing", "leasing_finance", "promotion", "warranty", "commercial_availability", "unclassified"}:
        base["status"] = {
            "catalogue_pricing": "commercial_price_review_required",
            "leasing_finance": "finance_review_required",
            "promotion": "promotion_review_required",
            "warranty": "warranty_review_required",
            "commercial_availability": "availability_review_required",
            "unclassified": "domain_review_required",
        }[candidate_domain]
        return base
    if candidate_domain in {"equipment", "equipment_availability"} and len(attribute_matches) == 1 and attribute_matches[0].get("data_type") != "boolean":
        base.update({"status": "candidate_domain_attribute_type_mismatch", "attribute_candidates": [attribute_matches[0].get("code", "")]})
        return base
    if candidate_domain == "technical" and len(attribute_matches) == 1 and attribute_matches[0].get("data_type") == "boolean":
        base.update({"status": "candidate_domain_attribute_type_mismatch", "attribute_candidates": [attribute_matches[0].get("code", "")]})
        return base
    if len(attribute_matches) != 1:
        base.update({
            "status": "needs_attribute_review" if not attribute_matches else "ambiguous_attribute",
            "attribute_candidates": [row.get("code", "") for row in attribute_matches],
            "configuration_candidates": linked,
        })
        return base
    attribute = attribute_matches[0]
    base["attribute_code"] = attribute["code"]
    if matched_label_alias_code:
        base["attribute_label_alias_resolution"] = {"source_scoped_label": item["field_label"], "canonical_code": attribute["code"]}
    if matched_legacy_aliases:
        base["attribute_alias_resolution"] = {
            "matched_legacy_code": matched_legacy_aliases[0],
            "canonical_code": attribute["code"],
        }
    if not linked:
        base.update({"status": "needs_configuration_review", "configuration_candidates": linked})
        return base
    active_configurations = {row.get("code") for row in configurations if row.get("status") == "active"}
    inactive = [code for code in linked if code not in active_configurations]
    if inactive:
        base.update({"status": "configuration_not_active", "inactive_configuration_candidates": inactive})
        return base
    legacy_codes = {alias for alias, canonical in attribute_aliases.items() if canonical == attribute["code"]}
    accepted_attribute_codes = {attribute["code"], *legacy_codes}
    per_configuration: dict[str, list[dict[str, str]]] = {}
    for configuration_code in linked:
        per_configuration[configuration_code] = [
            row for row in values
            if row.get("configuration_code") == configuration_code
            and row.get("attribute_code") in accepted_attribute_codes
            and row.get("source_code") == source_code
        ]
    exact_configurations = [
        code for code, rows in per_configuration.items()
        if any(values_match(row.get("value", ""), item["value"], attribute.get("data_type", "")) for row in rows)
    ]
    base["existing_row_ids"] = sorted({
        row.get("id", "")
        for rows in per_configuration.values() for row in rows if row.get("id")
    })
    if len(linked) > 1:
        # Multiple observations within a configuration can be legitimate source
        # variants (e.g. petrol/LPG acceleration or direct/LPG injection). Without
        # an explicit candidate-to-configuration assignment, they are not proof
        # of duplicate conflicts. Preserve the observed values for human review.
        base["existing_values_by_configuration"] = {
            code: sorted({row.get("value", "") for row in rows if row.get("value", "")})
            for code, rows in per_configuration.items() if rows
        }
        if len(exact_configurations) == len(linked):
            base.update({"status": "already_present", "existing_configurations": exact_configurations, "configuration_candidates": linked})
        elif exact_configurations:
            base.update({"status": "partially_present_multi_configuration", "existing_configurations": exact_configurations, "unmatched_configurations": sorted(set(linked) - set(exact_configurations)), "configuration_candidates": linked})
        else:
            base.update({"status": "needs_configuration_review", "configuration_candidates": linked, "reason": "candidate has no explicit per-configuration assignment; existing observations may contain valid per-configuration variants"})
        return base
    conflicting_rows = per_configuration[linked[0]]
    if len({normalize_scalar_value(row.get("value", ""), attribute.get("data_type", "")) for row in conflicting_rows}) > 1:
        base.update({"status": "existing_value_conflict", "conflicting_configurations": [linked[0]]})
        return base
    configuration_code = linked[0]
    base["configuration_code"] = configuration_code
    if exact_configurations:
        base["status"] = "already_present"
        return base
    if per_configuration[configuration_code]:
        base["status"] = "existing_value_conflict"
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
    attribute_aliases = load_code_aliases(master_dir, attributes)
    attribute_label_aliases = load_label_aliases(master_dir, source_code, attributes)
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
            attribute_aliases=attribute_aliases,
            attribute_label_aliases=attribute_label_aliases,
        )
        for item in candidate["candidates"]
    ]
    counts: dict[str, int] = {}
    domain_counts: dict[str, int] = {}
    for item in decisions:
        counts[item["status"]] = counts.get(item["status"], 0) + 1
        domain = item["candidate_domain"]
        domain_counts[domain] = domain_counts.get(domain, 0) + 1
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
            "candidate_domain_counts": domain_counts,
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
            receipt = load_verified_source_text_receipt(
                Path(__file__).resolve().parents[1], args.provenance_receipt
            )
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
