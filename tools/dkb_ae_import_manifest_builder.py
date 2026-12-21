#!/usr/bin/env python3
"""Build a strict AE import manifest from a package-scoped declarative plan."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any

from dkb_ae_import_manifest import (
    IMPORTER_REGISTRY,
    ManifestError,
    SOURCE_ROOTS,
    _safe_file,
    validate_manifest,
)
from dkb_ae_trusted_importers import IMPORTER_REGISTRY as TRUSTED_IMPORTERS

PACKAGE_ID_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{2,119}$")
OPERATION_ID_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{1,79}$")

SPEC_LOADERS = {
    "configuration_values": ("import_configuration_values", "load_spec"),
    "configuration_value_ranges": ("import_configuration_value_ranges", "load_spec"),
    "configuration_prices": ("import_configuration_prices", "load_spec"),
    "configuration_attribute_availability": (
        "import_configuration_attribute_availability",
        "load_spec",
    ),
}


class ManifestBuildError(ValueError):
    """Raised when a declarative package import plan cannot be compiled."""


def _load_canonical_spec(importer_type: str, spec_path: Path) -> tuple[set[str], set[str], int]:
    module_name, function_name = SPEC_LOADERS[importer_type]
    module = __import__(module_name, fromlist=[function_name])
    parsed = getattr(module, function_name)(spec_path)
    return (
        {row.configuration_code for row in parsed.rows},
        {row.source_code for row in parsed.rows},
        parsed.source_page,
    )


def build_manifest(
    root: Path,
    plan_path: Path,
    output_path: Path | None = None,
) -> dict[str, Any]:
    """Compile and validate a manifest; never execute an importer or mutate master data."""
    root = root.resolve()
    plan_path = plan_path.resolve(strict=True)
    try:
        relative_plan = plan_path.relative_to(root).as_posix()
    except ValueError as exc:
        raise ManifestBuildError("import plan must be inside the repository") from exc

    payload = json.loads(plan_path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict) or set(payload) != {"version", "package_id", "operations"}:
        raise ManifestBuildError("plan must contain exactly version, package_id and operations")
    package_id = payload["package_id"]
    if payload["version"] != 1 or not isinstance(package_id, str) or not PACKAGE_ID_RE.fullmatch(package_id):
        raise ManifestBuildError("unsupported plan version or invalid package_id")
    package_root = f"project/packages/{package_id}/"
    if not relative_plan.startswith(package_root):
        raise ManifestBuildError("import plan must be stored under its exact package directory")
    raw_operations = payload["operations"]
    if not isinstance(raw_operations, list) or not raw_operations:
        raise ManifestBuildError("operations must be a non-empty list")

    normalized: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    for index, item in enumerate(raw_operations):
        required = {
            "id", "importer_type", "spec_path", "source_path",
            "evidence_receipt", "page_numbers", "natural_key_fields",
        }
        if not isinstance(item, dict) or set(item) != required:
            raise ManifestBuildError(f"operation {index} must contain exactly {sorted(required)}")
        operation_id = item["id"]
        if not isinstance(operation_id, str) or not OPERATION_ID_RE.fullmatch(operation_id) or operation_id in seen_ids:
            raise ManifestBuildError(f"operation {index} has an invalid or duplicate id")
        seen_ids.add(operation_id)

        importer_type = item["importer_type"]
        if importer_type not in SPEC_LOADERS or importer_type not in TRUSTED_IMPORTERS:
            raise ManifestBuildError(f"operation {operation_id}: importer is not registered")
        for field in ("spec_path", "evidence_receipt"):
            value = item[field]
            if not isinstance(value, str) or not value.startswith(package_root):
                raise ManifestBuildError(f"operation {operation_id}: {field} must stay inside its package")
        spec_path = _safe_file(root, item["spec_path"], allowed_roots=(package_root,))
        if spec_path.suffix.lower() != ".json":
            raise ManifestBuildError(f"operation {operation_id}: import spec must be JSON")
        evidence_path = _safe_file(root, item["evidence_receipt"], allowed_roots=(package_root,))
        source_path = _safe_file(root, item["source_path"], allowed_roots=SOURCE_ROOTS)

        pages = item["page_numbers"]
        if (
            not isinstance(pages, list) or not pages
            or any(type(page) is not int or page < 1 for page in pages)
            or len(set(pages)) != len(pages)
        ):
            raise ManifestBuildError(f"operation {operation_id}: page_numbers must be unique positive integers")
        natural_keys = item["natural_key_fields"]
        if (
            not isinstance(natural_keys, list) or not natural_keys
            or any(not isinstance(value, str) or not value.strip() for value in natural_keys)
            or len(set(natural_keys)) != len(natural_keys)
        ):
            raise ManifestBuildError(f"operation {operation_id}: natural_key_fields must be unique non-empty strings")

        try:
            configurations, sources, source_page = _load_canonical_spec(importer_type, spec_path)
        except (ImportError, ValueError, RuntimeError, KeyError, TypeError) as exc:
            raise ManifestBuildError(f"operation {operation_id}: canonical spec rejected: {exc}") from exc
        if not configurations or len(sources) != 1:
            raise ManifestBuildError(f"operation {operation_id}: spec must identify configurations and exactly one source")
        if source_page not in pages:
            raise ManifestBuildError(f"operation {operation_id}: spec source page is absent from page_numbers")

        evidence = json.loads(evidence_path.read_text(encoding="utf-8"))
        source_code = next(iter(sources))
        source_digest = hashlib.sha256(source_path.read_bytes()).hexdigest()
        if (
            not isinstance(evidence, dict)
            or evidence.get("source_code") != source_code
            or evidence.get("source_sha256") != source_digest
        ):
            raise ManifestBuildError(f"operation {operation_id}: evidence receipt source identity/hash mismatch")

        provenance_fields: dict[str, Any] = {}
        candidate_origin = evidence.get("candidate_origin")
        has_provenance_fields = any(
            field in evidence
            for field in ("artifact_provenance_receipt", "provenance_receipt_sha256")
        )
        if candidate_origin is None:
            if has_provenance_fields:
                raise ManifestBuildError(
                    f"operation {operation_id}: provenance fields require an Ollama candidate origin"
                )
        elif candidate_origin == "ollama_semantic_extraction":
            receipt_path = evidence.get("artifact_provenance_receipt")
            receipt_sha = evidence.get("provenance_receipt_sha256")
            if not isinstance(receipt_path, str) or not isinstance(receipt_sha, str):
                raise ManifestBuildError(
                    f"operation {operation_id}: Ollama evidence requires a canonical artifact provenance receipt"
                )
            provenance_fields = {
                "candidate_origin": candidate_origin,
                "artifact_provenance_receipt": receipt_path,
                "provenance_receipt_sha256": receipt_sha,
            }
        else:
            raise ManifestBuildError(
                f"operation {operation_id}: unsupported candidate_origin {candidate_origin!r}"
            )

        normalized.append({
            "id": operation_id,
            "importer_type": importer_type,
            "spec_path": item["spec_path"],
            "source_code": source_code,
            "source_path": item["source_path"],
            "source_sha256": source_digest,
            "evidence_receipt": item["evidence_receipt"],
            "page_numbers": pages,
            "configuration_codes": sorted(configurations),
            "natural_key_fields": natural_keys,
            "target_tables": sorted(IMPORTER_REGISTRY[importer_type]),
            **provenance_fields,
        })

    manifest = {
        "version": 1,
        "package_id": package_id,
        "operations": normalized,
    }
    destination = output_path or (root / package_root / "import-manifest.json")
    destination = destination.resolve()
    try:
        destination.relative_to((root / package_root).resolve())
    except ValueError as exc:
        raise ManifestBuildError("output manifest must stay inside its exact package directory") from exc
    if destination.exists():
        raise ManifestBuildError("refusing to overwrite an existing import manifest")

    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    try:
        validated = validate_manifest(root, destination)
    except Exception:
        destination.unlink(missing_ok=True)
        raise
    return {
        "status": "manifest_built_and_validated_no_import",
        "package_id": package_id,
        "plan_path": relative_plan,
        "manifest_path": validated["manifest_path"],
        "operation_count": validated["operation_count"],
        "writes_performed": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", type=Path, required=True)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    root = args.root.resolve()
    plan = args.plan if args.plan.is_absolute() else root / args.plan
    output = args.output
    if output is not None and not output.is_absolute():
        output = root / output
    try:
        result = build_manifest(root, plan, output)
    except (OSError, json.JSONDecodeError, ManifestError, ManifestBuildError) as exc:
        print(json.dumps({"status": "manifest_build_failed", "error": str(exc)}, ensure_ascii=False, indent=2))
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
