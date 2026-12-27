#!/usr/bin/env python3
"""Validate a declarative, package-scoped AE import manifest (no writes)."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
from pathlib import Path
from typing import Any

from dkb_ae_trusted_importers import IMPORTER_REGISTRY as TRUSTED_IMPORTERS
from dkb_ae_artifact_provenance import (
    ProvenanceReceiptError,
    load_verified_source_text_receipt,
    validate_receipt_page_hash,
    validate_receipt_source_identity,
)

SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
PACKAGE_ID_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{2,119}$")

# These are semantic importer classes, not executable command strings.
# A later trusted adapter maps each class to fixed repository code.
IMPORTER_REGISTRY: dict[str, frozenset[str]] = {
    importer_type: frozenset({target_path})
    for importer_type, (_, target_path) in TRUSTED_IMPORTERS.items()
}

# Official brochure PDFs are accepted only through registered source identity in sources.csv,
# package/spec source_code matching and the exact SHA-256 verified below.
SOURCE_ROOTS = ("sources/", "project/sources/", "data/source_intake/", "PDF/Cenniki/", "PDF/Broszury/", "owner_supplied/")

def _validate_registered_brochure_source(
    root: Path, source_code: str, source_path: str, source_sha256: str
) -> None:
    """Require brochure sources to match one active official row in sources.csv."""
    registry = root / "data" / "master" / "sources.csv"
    if not registry.is_file():
        raise ManifestError("official brochure source registry is missing")
    with registry.open("r", encoding="utf-8-sig", newline="") as handle:
        matches = [
            row for row in csv.DictReader(handle)
            if row.get("code") == source_code
        ]
    if len(matches) != 1:
        raise ManifestError("official brochure source_code must match exactly one sources.csv record")
    row = matches[0]
    if (
        row.get("source_type") != "brochure_pdf"
        or row.get("publisher") != "Dacia"
        or row.get("market") != "PL"
        or row.get("status") != "active"
        or row.get("file_path") != source_path
        or row.get("sha256") != source_sha256
    ):
        raise ManifestError("official brochure source identity/path/SHA-256 differs from sources.csv")



class ManifestError(ValueError):
    """Raised when an import manifest violates the trusted contract."""


def _safe_file(root: Path, relative: str, *, allowed_roots: tuple[str, ...]) -> Path:
    if not isinstance(relative, str) or not relative or relative.startswith("/") or "\\" in relative:
        raise ManifestError(f"invalid repository-relative path: {relative!r}")
    parts = relative.split("/")
    if any(part in {"", ".", ".."} for part in parts):
        raise ManifestError(f"path traversal or empty component: {relative!r}")
    if not any(relative.startswith(prefix) for prefix in allowed_roots):
        raise ManifestError(f"path is outside approved roots: {relative}")
    candidate = root.joinpath(*parts)
    cursor = root
    for part in parts:
        cursor = cursor / part
        if cursor.is_symlink():
            raise ManifestError(f"symlink paths are not permitted: {relative}")
    resolved_root = root.resolve()
    resolved = candidate.resolve(strict=True)
    if resolved_root not in resolved.parents:
        raise ManifestError(f"path escapes repository: {relative}")
    if not resolved.is_file():
        raise ManifestError(f"path is not a regular file: {relative}")
    return resolved


def validate_manifest(root: Path, manifest_path: Path) -> dict[str, Any]:
    """Validate identities, evidence, hashes and exact mappings without importing."""
    root = root.resolve()
    manifest_path = manifest_path.resolve(strict=True)
    try:
        relative_manifest = manifest_path.relative_to(root).as_posix()
    except ValueError as exc:
        raise ManifestError("manifest must be inside the repository") from exc
    payload = json.loads(manifest_path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict) or set(payload) != {"version", "package_id", "operations"}:
        raise ManifestError("manifest must contain exactly version, package_id and operations")
    package_id = payload["package_id"]
    if payload["version"] != 1 or not isinstance(package_id, str) or not PACKAGE_ID_RE.fullmatch(package_id):
        raise ManifestError("unsupported version or invalid package_id")
    package_root = f"project/packages/{package_id}/"
    if not relative_manifest.startswith(package_root):
        raise ManifestError("manifest must be stored under its exact package directory")
    operations = payload["operations"]
    if not isinstance(operations, list) or not operations:
        raise ManifestError("operations must be a non-empty list")

    seen_ids: set[str] = set()
    normalized: list[dict[str, Any]] = []
    for index, operation in enumerate(operations):
        required = {
            "id", "importer_type", "spec_path", "source_code", "source_path",
            "source_sha256", "evidence_receipt", "page_numbers",
            "configuration_codes", "natural_key_fields", "target_tables",
        }
        optional = {"candidate_origin", "artifact_provenance_receipt", "provenance_receipt_sha256"}
        if (
            not isinstance(operation, dict)
            or not required.issubset(operation)
            or set(operation) - required - optional
        ):
            raise ManifestError(f"operation {index} has missing or unknown fields")
        op_id = operation["id"]
        if not isinstance(op_id, str) or not re.fullmatch(r"[a-z0-9][a-z0-9_-]{1,79}", op_id) or op_id in seen_ids:
            raise ManifestError(f"operation {index} has invalid or duplicate id")
        seen_ids.add(op_id)
        importer_type = operation["importer_type"]
        if importer_type not in IMPORTER_REGISTRY:
            raise ManifestError(f"unregistered importer type: {importer_type!r}")
        if operation["target_tables"] != sorted(IMPORTER_REGISTRY[importer_type]):
            raise ManifestError(f"operation {op_id}: target_tables do not match trusted importer registry")
        for field in ("spec_path", "evidence_receipt"):
            path = operation[field]
            if not isinstance(path, str) or not path.startswith(package_root):
                raise ManifestError(f"operation {op_id}: {field} must stay inside its package")
        spec = _safe_file(root, operation["spec_path"], allowed_roots=(package_root,))
        if spec.suffix.lower() != ".json":
            raise ManifestError(f"operation {op_id}: import spec must be JSON")
        # Reuse the canonical importer parser so a generic JSON document cannot
        # masquerade as an executable import specification.
        try:
            if importer_type == "configuration_values":
                from import_configuration_values import load_spec
                parsed_spec = load_spec(spec)
                spec_configurations = {row.configuration_code for row in parsed_spec.rows}
                spec_sources = {row.source_code for row in parsed_spec.rows}
                spec_page = parsed_spec.source_page
            elif importer_type == "configuration_value_ranges":
                from import_configuration_value_ranges import load_spec
                parsed_spec = load_spec(spec)
                spec_configurations = {row.configuration_code for row in parsed_spec.rows}
                spec_sources = {row.source_code for row in parsed_spec.rows}
                spec_page = parsed_spec.source_page
            elif importer_type == "configuration_prices":
                from import_configuration_prices import load_spec
                parsed_spec = load_spec(spec)
                spec_configurations = {row.configuration_code for row in parsed_spec.rows}
                spec_sources = {row.source_code for row in parsed_spec.rows}
                spec_page = parsed_spec.source_page
            elif importer_type == "configuration_attribute_availability":
                from import_configuration_attribute_availability import load_spec
                parsed_spec = load_spec(spec)
                spec_configurations = {row.configuration_code for row in parsed_spec.rows}
                spec_sources = {row.source_code for row in parsed_spec.rows}
                spec_page = parsed_spec.source_page
            else:
                raise ManifestError(f"operation {op_id}: no manifest validator for {importer_type!r}")
        except (ImportError, ValueError, RuntimeError) as exc:
            raise ManifestError(f"operation {op_id}: canonical {importer_type} importer rejected spec: {exc}") from exc
        declared_configurations = operation["configuration_codes"]
        actual_configurations = sorted(spec_configurations)
        if declared_configurations != actual_configurations:
            raise ManifestError(f"operation {op_id}: configuration_codes do not exactly match canonical spec rows")
        if spec_sources != {operation["source_code"]}:
            raise ManifestError(f"operation {op_id}: spec source_code differs from manifest source")
        if spec_page not in operation["page_numbers"]:
            raise ManifestError(f"operation {op_id}: canonical spec source_page is absent from reviewed page_numbers")

        source = _safe_file(root, operation["source_path"], allowed_roots=SOURCE_ROOTS)
        source_hash = operation["source_sha256"]
        if not isinstance(source_hash, str) or not SHA256_RE.fullmatch(source_hash):
            raise ManifestError(f"operation {op_id}: invalid source SHA-256")
        actual_hash = hashlib.sha256(source.read_bytes()).hexdigest()
        if actual_hash != source_hash:
            raise ManifestError(f"operation {op_id}: source SHA-256 mismatch")
        if operation["source_path"].startswith("PDF/Broszury/"):
            _validate_registered_brochure_source(root, operation["source_code"], operation["source_path"], actual_hash)

        evidence_path = _safe_file(root, operation["evidence_receipt"], allowed_roots=(package_root,))
        evidence = json.loads(evidence_path.read_text(encoding="utf-8"))
        if not isinstance(evidence, dict) or evidence.get("source_code") != operation["source_code"] or evidence.get("source_sha256") != source_hash:
            raise ManifestError(f"operation {op_id}: evidence receipt source identity/hash mismatch")
        pages = operation["page_numbers"]
        if not isinstance(pages, list) or not pages or any(type(page) is not int or page < 1 for page in pages) or len(set(pages)) != len(pages):
            raise ManifestError(f"operation {op_id}: page_numbers must be unique positive integers")
        page_records = evidence.get("pages")
        if not isinstance(page_records, list):
            raise ManifestError(f"operation {op_id}: evidence receipt has no page records")
        reviewed = {
            record.get("page") for record in page_records
            if isinstance(record, dict) and record.get("disposition") == "reviewed"
        }
        if not set(pages).issubset(reviewed):
            raise ManifestError(f"operation {op_id}: requested pages lack reviewed evidence")
        candidate_origin = evidence.get("candidate_origin")
        provenance_fields_present = any(
            field in operation for field in (
                "candidate_origin", "artifact_provenance_receipt", "provenance_receipt_sha256"
            )
        )
        if candidate_origin is None:
            if provenance_fields_present:
                raise ManifestError(f"operation {op_id}: provenance fields require an Ollama candidate origin")
        elif candidate_origin != "ollama_semantic_extraction":
            raise ManifestError(f"operation {op_id}: unsupported candidate_origin {candidate_origin!r}")
        else:
            if operation.get("candidate_origin") != candidate_origin:
                raise ManifestError(f"operation {op_id}: manifest candidate_origin differs from evidence receipt")
            receipt_path = operation.get("artifact_provenance_receipt")
            receipt_hash = operation.get("provenance_receipt_sha256")
            if (
                not isinstance(receipt_path, str)
                or evidence.get("artifact_provenance_receipt") != receipt_path
                or not isinstance(receipt_hash, str)
                or evidence.get("provenance_receipt_sha256") != receipt_hash
            ):
                raise ManifestError(f"operation {op_id}: canonical artifact provenance receipt reference is missing or inconsistent")
            for field in ("source_path", "document_date", "market", "page_count", "origin_artifact_id", "origin_artifact_sha256"):
                if field not in evidence:
                    raise ManifestError(f"operation {op_id}: Ollama evidence receipt is missing {field}")
            if evidence["source_path"] != operation["source_path"]:
                raise ManifestError(f"operation {op_id}: Ollama evidence source_path differs from manifest source")
            try:
                artifact_receipt = load_verified_source_text_receipt(root, receipt_path)
                validate_receipt_source_identity(
                    artifact_receipt,
                    source_code=operation["source_code"],
                    source_sha256=source_hash,
                    source_path=operation["source_path"],
                    document_date=evidence["document_date"],
                    market=evidence["market"],
                    page_count=evidence["page_count"],
                    origin_artifact_id=evidence["origin_artifact_id"],
                    artifact_sha256=evidence["origin_artifact_sha256"],
                    receipt_sha256=receipt_hash,
                )
                for page_number in pages:
                    page_matches = [
                        record for record in page_records
                        if isinstance(record, dict)
                        and record.get("page") == page_number
                        and record.get("disposition") == "reviewed"
                    ]
                    if len(page_matches) != 1:
                        raise ProvenanceReceiptError(
                            f"reviewed Ollama evidence must contain exactly one record for page {page_number}"
                        )
                    page_record = page_matches[0]
                    validate_receipt_page_hash(
                        artifact_receipt,
                        page_number=page_number,
                        page_text_sha256=page_record.get("page_text_sha256", ""),
                        page_text_size_bytes=page_record.get("page_text_size_bytes", -1),
                    )
            except ProvenanceReceiptError as exc:
                raise ManifestError(f"operation {op_id}: {exc}") from exc
        for field in ("configuration_codes", "natural_key_fields"):
            values = operation[field]
            if not isinstance(values, list) or not values or any(not isinstance(value, str) or not value.strip() for value in values) or len(set(values)) != len(values):
                raise ManifestError(f"operation {op_id}: {field} must be unique non-empty strings")
        if not isinstance(operation["source_code"], str) or not operation["source_code"].strip():
            raise ManifestError(f"operation {op_id}: source_code is required")
        normalized.append({**operation, "source_sha256": actual_hash})

    return {
        "status": "manifest_validated_no_import",
        "package_id": package_id,
        "manifest_path": relative_manifest,
        "operation_count": len(normalized),
        "operations": normalized,
        "writes_performed": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    try:
        result = validate_manifest(args.root, args.manifest if args.manifest.is_absolute() else args.root / args.manifest)
    except (OSError, json.JSONDecodeError, ManifestError) as exc:
        print(json.dumps({"status": "invalid_manifest", "error": str(exc)}, indent=2))
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
