#!/usr/bin/env python3
"""Validate canonical GitHub-verified source-text artifact provenance receipts."""
from __future__ import annotations

import csv
import hashlib
import json
import re
from pathlib import Path, PurePosixPath
from typing import Any

SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
RUN_SHA_RE = re.compile(r"^[0-9a-f]{40}$")
RECEIPT_ROOT = "data/source_intake/verified_input_bundle_receipts/"
REQUIRED_VERIFICATIONS = (
    "origin_run_completed_successfully",
    "origin_run_on_main",
    "artifact_belongs_to_exact_run",
    "downloaded_zip_matches_github_api_sha256",
    "zip_paths_safe_and_unique",
    "capture_manifest_matches_registered_source",
    "all_retained_page_text_files_present_and_hashed",
)


class ProvenanceReceiptError(ValueError):
    """Raised when a source-artifact provenance receipt is not trustworthy."""


def validate_receipt_payload(receipt: dict[str, Any]) -> dict[str, Any]:
    """Validate receipt structure, canonical digest and trusted verification flags."""
    if not isinstance(receipt, dict):
        raise ProvenanceReceiptError("provenance receipt must be a JSON object")
    if receipt.get("schema_version") != 1 or receipt.get("kind") != "dkb_verified_source_text_artifact_receipt":
        raise ProvenanceReceiptError("unsupported verified input-artifact receipt kind")
    if receipt.get("repository") != "xbodzio7/Dacia-Knowledge-Base":
        raise ProvenanceReceiptError("provenance receipt belongs to a different repository")

    recorded_hash = receipt.get("receipt_sha256")
    if not isinstance(recorded_hash, str) or not SHA256_RE.fullmatch(recorded_hash):
        raise ProvenanceReceiptError("provenance receipt SHA-256 is missing or malformed")
    canonical_receipt = dict(receipt)
    canonical_receipt.pop("receipt_sha256", None)
    canonical_bytes = json.dumps(
        canonical_receipt, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    if hashlib.sha256(canonical_bytes).hexdigest() != recorded_hash:
        raise ProvenanceReceiptError("provenance receipt SHA-256 integrity check failed")

    verification = receipt.get("verification")
    if not isinstance(verification, dict) or any(
        verification.get(key) is not True for key in REQUIRED_VERIFICATIONS
    ):
        raise ProvenanceReceiptError("provenance receipt is missing required successful verification attestations")

    if type(receipt.get("origin_workflow_run_id")) is not int or receipt["origin_workflow_run_id"] < 1:
        raise ProvenanceReceiptError("provenance receipt origin workflow run ID is invalid")
    if not isinstance(receipt.get("origin_workflow_run_sha"), str) or not RUN_SHA_RE.fullmatch(
        receipt["origin_workflow_run_sha"]
    ):
        raise ProvenanceReceiptError("provenance receipt origin workflow run SHA is invalid")
    if type(receipt.get("origin_artifact_id")) is not int or receipt["origin_artifact_id"] < 1:
        raise ProvenanceReceiptError("provenance receipt origin artifact ID is invalid")
    if not isinstance(receipt.get("origin_artifact_name"), str) or not receipt["origin_artifact_name"].strip():
        raise ProvenanceReceiptError("provenance receipt origin artifact name is invalid")
    artifact_digest = receipt.get("origin_artifact_digest")
    if not isinstance(artifact_digest, str) or not re.fullmatch(r"sha256:[0-9a-f]{64}", artifact_digest):
        raise ProvenanceReceiptError("provenance receipt GitHub artifact digest is invalid")
    if type(receipt.get("origin_archive_size_bytes")) is not int or receipt["origin_archive_size_bytes"] < 1:
        raise ProvenanceReceiptError("provenance receipt archive size is invalid")

    for field in ("source_code", "source_sha256", "source_path", "document_date", "market", "verified_at_utc"):
        if not isinstance(receipt.get(field), str) or not receipt[field].strip():
            raise ProvenanceReceiptError(f"provenance receipt {field} is missing")
    if not SHA256_RE.fullmatch(receipt["source_sha256"]):
        raise ProvenanceReceiptError("provenance receipt source SHA-256 is malformed")
    page_count = receipt.get("page_count")
    if type(page_count) is not int or page_count < 1:
        raise ProvenanceReceiptError("provenance receipt page_count is invalid")
    pages = receipt.get("page_text_files")
    if not isinstance(pages, list) or len(pages) != page_count:
        raise ProvenanceReceiptError("provenance receipt page-text inventory is incomplete")
    expected_names = {f"page-{number:02d}.txt" for number in range(1, page_count + 1)}
    seen_names: set[str] = set()
    for entry in pages:
        if not isinstance(entry, dict):
            raise ProvenanceReceiptError("provenance receipt page entry must be an object")
        name = entry.get("file")
        if not isinstance(name, str) or name not in expected_names or name in seen_names:
            raise ProvenanceReceiptError("provenance receipt page-text filenames are invalid or duplicated")
        seen_names.add(name)
        if type(entry.get("size_bytes")) is not int or entry["size_bytes"] < 0:
            raise ProvenanceReceiptError(f"provenance receipt byte size is invalid for {name}")
        if not isinstance(entry.get("sha256"), str) or not SHA256_RE.fullmatch(entry["sha256"]):
            raise ProvenanceReceiptError(f"provenance receipt SHA-256 is invalid for {name}")
    if seen_names != expected_names:
        raise ProvenanceReceiptError("provenance receipt page-text inventory is not contiguous")
    return receipt


def validate_receipt_against_source_registry(root: Path, receipt: dict[str, Any]) -> None:
    """Bind the receipt to one active canonical source-registry row."""
    registry = root.resolve() / "data/master/sources.csv"
    if not registry.is_file():
        raise ProvenanceReceiptError("canonical source registry is missing")
    try:
        with registry.open("r", encoding="utf-8-sig", newline="") as handle:
            matches = [
                row for row in csv.DictReader(handle)
                if row.get("code") == receipt["source_code"]
            ]
    except OSError as exc:
        raise ProvenanceReceiptError("canonical source registry cannot be read") from exc
    if len(matches) != 1:
        raise ProvenanceReceiptError("provenance receipt source code is not unique in the canonical source registry")
    source = matches[0]
    expected = {
        "sha256": receipt["source_sha256"],
        "file_path": receipt["source_path"],
        "document_date": receipt["document_date"],
        "market": receipt["market"],
        "status": "active",
    }
    for field, value in expected.items():
        if source.get(field) != value:
            raise ProvenanceReceiptError(
                f"provenance receipt {field} does not match the active canonical source registry"
            )


def load_verified_source_text_receipt(root: Path, receipt_path: str | Path) -> dict[str, Any]:
    """Load a receipt only from the canonical repository receipt directory."""
    root = root.resolve()
    supplied = Path(receipt_path)
    if supplied.is_absolute():
        try:
            relative = supplied.resolve(strict=True).relative_to(root)
        except (OSError, ValueError) as exc:
            raise ProvenanceReceiptError("provenance receipt must be inside the repository") from exc
    else:
        relative = supplied
    relative_text = relative.as_posix()
    parts = relative_text.split("/")
    if (
        "\\" in relative_text
        or not relative_text.startswith(RECEIPT_ROOT)
        or any(part in {"", ".", ".."} for part in parts)
    ):
        raise ProvenanceReceiptError("provenance receipt must be read from the canonical repository receipt directory")
    candidate = root.joinpath(*parts)
    cursor = root
    for part in parts:
        cursor = cursor / part
        if cursor.is_symlink():
            raise ProvenanceReceiptError("provenance receipt paths cannot contain symlinks")
    try:
        resolved = candidate.resolve(strict=True)
    except OSError as exc:
        raise ProvenanceReceiptError("canonical provenance receipt file is missing") from exc
    if root not in resolved.parents or not resolved.is_file():
        raise ProvenanceReceiptError("canonical provenance receipt path is not a regular repository file")
    try:
        payload = json.loads(resolved.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ProvenanceReceiptError("canonical provenance receipt is unreadable or invalid JSON") from exc
    validated = validate_receipt_payload(payload)
    validate_receipt_against_source_registry(root, validated)
    return validated


def validate_receipt_source_identity(
    receipt: dict[str, Any],
    *,
    source_code: str,
    source_sha256: str,
    source_path: str,
    document_date: str | None = None,
    market: str | None = None,
    page_count: int | None = None,
    origin_artifact_id: int | str | None = None,
    artifact_sha256: str | None = None,
    receipt_sha256: str | None = None,
) -> None:
    """Bind a valid receipt to the exact source and artifact declared by a package."""
    expected = {
        "source_code": source_code,
        "source_sha256": source_sha256,
        "source_path": source_path,
    }
    if document_date is not None:
        expected["document_date"] = document_date
    if market is not None:
        expected["market"] = market
    if page_count is not None:
        expected["page_count"] = page_count
    for field, value in expected.items():
        if receipt.get(field) != value:
            raise ProvenanceReceiptError(f"provenance receipt {field} does not match package source identity")
    if origin_artifact_id is not None and str(receipt.get("origin_artifact_id")) != str(origin_artifact_id):
        raise ProvenanceReceiptError("provenance receipt artifact ID does not match package evidence")
    if artifact_sha256 is not None:
        normalized = artifact_sha256.removeprefix("sha256:")
        if receipt.get("origin_artifact_digest") != f"sha256:{normalized}":
            raise ProvenanceReceiptError("provenance receipt artifact digest does not match package evidence")
    if receipt_sha256 is not None and receipt.get("receipt_sha256") != receipt_sha256:
        raise ProvenanceReceiptError("package evidence receipt SHA-256 does not match canonical provenance receipt")


def validate_receipt_page_hash(
    receipt: dict[str, Any],
    *,
    page_number: int,
    page_text_sha256: str,
    page_text_size_bytes: int,
) -> dict[str, Any]:
    """Require a reviewed page's exact hash and byte size to match the trusted receipt."""
    if type(page_number) is not int or page_number < 1:
        raise ProvenanceReceiptError("page number must be a positive integer")
    page_name = f"page-{page_number:02d}.txt"
    entries = [
        item for item in receipt["page_text_files"]
        if item.get("file") == page_name
    ]
    if len(entries) != 1:
        raise ProvenanceReceiptError(f"provenance receipt does not uniquely record {page_name}")
    entry = entries[0]
    if entry["sha256"] != page_text_sha256:
        raise ProvenanceReceiptError(f"{page_name} hash does not match trusted source-artifact receipt")
    if entry["size_bytes"] != page_text_size_bytes:
        raise ProvenanceReceiptError(f"{page_name} byte size does not match trusted source-artifact receipt")
    return entry


def validate_receipt_page_text(
    receipt: dict[str, Any],
    *,
    page_number: int,
    page_text: bytes,
) -> dict[str, Any]:
    digest = hashlib.sha256(page_text).hexdigest()
    return validate_receipt_page_hash(
        receipt,
        page_number=page_number,
        page_text_sha256=digest,
        page_text_size_bytes=len(page_text),
    )
