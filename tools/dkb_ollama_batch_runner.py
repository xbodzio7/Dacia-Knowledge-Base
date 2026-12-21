#!/usr/bin/env python3
"""Run the local Ollama candidate extractor on explicitly selected retained page texts.

This is a local candidate-generation helper, not an AE importer. It validates the
source identity against the canonical current-cennik registry and never writes
master data or creates import specifications.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

try:
    from tools.dkb_ollama_semantic_extractor import (
        DEFAULT_BASE_URL,
        DEFAULT_MODEL,
        OllamaClient,
        SemanticExtractionError,
        extract_candidates,
    )
except ModuleNotFoundError:  # direct execution from tools/
    from dkb_ollama_semantic_extractor import (  # type: ignore[no-redef]
        DEFAULT_BASE_URL,
        DEFAULT_MODEL,
        OllamaClient,
        SemanticExtractionError,
        extract_candidates,
    )

REGISTRY_URL = (
    "https://raw.githubusercontent.com/xbodzio7/Dacia-Knowledge-Base/"
    "main/data/source_intake/official_cennik_source_priority_20261215.json"
)
PAGE_NAME_RE = re.compile(r"^page-(\d{2,3})\.txt$")


class BatchError(RuntimeError):
    """Raised when a batch input or retained result violates the local contract."""


def _read_json(path: Path) -> dict[str, Any]:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise BatchError(f"cannot read valid JSON from {path}: {exc}") from exc
    if not isinstance(payload, dict):
        raise BatchError(f"{path} must contain a JSON object")
    return payload


def load_canonical_registry(timeout: int = 30) -> dict[str, Any]:
    """Fetch only the fixed public DKB registry; no user-controlled remote URL."""
    request = urllib.request.Request(
        REGISTRY_URL,
        headers={"Accept": "application/json", "User-Agent": "DKB-local-Ollama-runner/1"},
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            raw = response.read(2_000_001)
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise BatchError(f"cannot retrieve canonical DKB source registry: {exc}") from exc
    if len(raw) > 2_000_000:
        raise BatchError("canonical source registry exceeds the 2 MB safety limit")
    try:
        payload = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise BatchError("canonical source registry is not valid UTF-8 JSON") from exc
    if not isinstance(payload, dict) or payload.get("kind") != "official_polish_cennik_temporal_priority":
        raise BatchError("canonical source registry has an unexpected contract")
    return payload


def validate_manifest(manifest: dict[str, Any], registry: dict[str, Any]) -> dict[str, Any]:
    required = {
        "kind", "source_code", "source_sha256", "source_path",
        "document_date", "market", "page_count", "pages",
        "extraction_reused", "pdf_reextracted",
    }
    missing = required - set(manifest)
    if missing:
        raise BatchError(f"input manifest is missing fields: {sorted(missing)}")
    if manifest["kind"] != "dkb_existing_page_text_input_bundle":
        raise BatchError("unsupported input bundle kind")
    if manifest["market"] != "PL" or manifest["extraction_reused"] is not True:
        raise BatchError("only reused Polish source page text is accepted")
    if manifest["pdf_reextracted"] is not False:
        raise BatchError("batch input must explicitly confirm that the PDF was not re-extracted")
    source_sha = manifest["source_sha256"]
    if not isinstance(source_sha, str) or not re.fullmatch(r"[0-9a-f]{64}", source_sha):
        raise BatchError("manifest source_sha256 must be lowercase SHA-256")
    page_count = manifest["page_count"]
    if type(page_count) is not int or page_count < 1 or page_count > 500:
        raise BatchError("manifest page_count is invalid")
    pages = manifest["pages"]
    if (
        not isinstance(pages, list) or not pages
        or any(not isinstance(name, str) or not PAGE_NAME_RE.fullmatch(name) for name in pages)
        or len(set(pages)) != len(pages)
    ):
        raise BatchError("manifest pages must be unique page-NN.txt names")
    expected_names = [f"page-{number:02d}.txt" for number in range(1, page_count + 1)]
    if pages != expected_names:
        raise BatchError("manifest page list must cover every physical page in order")

    sources = registry.get("current_sources")
    if not isinstance(sources, list):
        raise BatchError("canonical registry has no current_sources list")
    matches = [
        item for item in sources
        if isinstance(item, dict) and item.get("source_code") == manifest["source_code"]
    ]
    if len(matches) != 1:
        raise BatchError("source_code is not a unique current source in the canonical registry")
    source = matches[0]
    comparisons = {
        "sha256": "source_sha256",
        "repository_path": "source_path",
        "document_date": "document_date",
        "market": "market",
    }
    for registry_key, manifest_key in comparisons.items():
        if source.get(registry_key) != manifest.get(manifest_key):
            raise BatchError(
                f"manifest {manifest_key} does not match canonical registry {registry_key}"
            )
    if source.get("model_year") != "MY26" or source.get("temporal_role") != "current":
        raise BatchError("only a current Polish MY26 cennik is eligible")
    return source


def parse_pages(value: str, page_count: int, available: list[str]) -> list[int]:
    try:
        numbers = [int(part.strip()) for part in value.split(",") if part.strip()]
    except ValueError as exc:
        raise BatchError("--pages must be a comma-separated list of page numbers") from exc
    if not numbers or len(numbers) != len(set(numbers)):
        raise BatchError("--pages must contain unique positive page numbers")
    if any(number < 1 or number > page_count for number in numbers):
        raise BatchError("--pages contains a number outside the physical document")
    allowed = {int(PAGE_NAME_RE.fullmatch(name).group(1)) for name in available}
    if any(number not in allowed for number in numbers):
        raise BatchError("--pages includes a page not present in the input bundle")
    return numbers


def _existing_result(path: Path, source: dict[str, Any], page: int, input_hash: str) -> bool:
    if not path.exists():
        return False
    result = _read_json(path)
    identity = result.get("source", {})
    safety = result.get("safety", {})
    if (
        result.get("kind") != "dkb_ollama_semantic_candidates"
        or identity.get("source_code") != source["source_code"]
        or identity.get("source_sha256") != source["sha256"]
        or identity.get("page") != page
        or result.get("input_text_sha256") != input_hash
        or safety.get("candidate_only") is not True
        or safety.get("master_data_mutated") is not False
    ):
        raise BatchError(f"existing output conflicts with current source/page input: {path}")
    return True


def run_batch(
    *,
    manifest_path: Path,
    page_text_dir: Path,
    output_dir: Path,
    pages: list[int],
    registry: dict[str, Any],
    client: OllamaClient,
) -> dict[str, Any]:
    manifest = _read_json(manifest_path)
    source = validate_manifest(manifest, registry)
    output_dir.mkdir(parents=True, exist_ok=True)
    created: list[str] = []
    reused: list[str] = []
    skipped_empty: list[int] = []

    for page in pages:
        page_name = f"page-{page:02d}.txt"
        text_path = page_text_dir / page_name
        try:
            source_text = text_path.read_text(encoding="utf-8")
        except OSError as exc:
            raise BatchError(f"cannot read selected page text {text_path}: {exc}") from exc
        if not source_text.strip():
            skipped_empty.append(page)
            print(f"Page {page}/{manifest['page_count']}: empty, skipped.", flush=True)
            continue

        input_hash = hashlib.sha256(source_text.encode("utf-8")).hexdigest()
        output_path = output_dir / f"page-{page:02d}.candidates.json"
        if _existing_result(output_path, source, page, input_hash):
            reused.append(output_path.name)
            print(f"Page {page}/{manifest['page_count']}: existing verified result reused.", flush=True)
            continue

        print(f"Page {page}/{manifest['page_count']}: sending text to local Ollama; waiting for model response...", flush=True)

        result = extract_candidates(
            source_text,
            source_code=source["source_code"],
            source_sha256=source["sha256"],
            page=page,
            client=client,
        )
        result["input_bundle"] = {
            "manifest_name": manifest_path.name,
            "origin_artifact_id": manifest.get("origin_artifact_id"),
            "artifact_sha256": manifest.get("artifact_sha256"),
            "extraction_reused": True,
            "pdf_reextracted": False,
        }
        try:
            with output_path.open("x", encoding="utf-8", newline="\n") as handle:
                json.dump(result, handle, ensure_ascii=False, indent=2)
                handle.write("\n")
        except FileExistsError as exc:
            raise BatchError(f"output appeared during processing; refusing overwrite: {output_path}") from exc
        except OSError as exc:
            output_path.unlink(missing_ok=True)
            raise BatchError(f"cannot retain candidate output {output_path}: {exc}") from exc
        created.append(output_path.name)
        print(f"Page {page}/{manifest['page_count']}: complete; {len(result.get('candidates', []))} candidates saved.", flush=True)

    return {
        "status": "candidate_batch_completed",
        "source_code": source["source_code"],
        "source_sha256": source["sha256"],
        "selected_pages": pages,
        "created": created,
        "reused": reused,
        "skipped_empty_pages": skipped_empty,
        "candidate_only": True,
        "canonical_mapping_performed": False,
        "master_data_mutated": False,
        "note": (
            "Quotes are verified against supplied page text. AE must independently "
            "verify page-text provenance and canonical mappings before any import."
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--page-text-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--pages", required=True, help="Explicit comma-separated pages; never defaults to all pages")
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL)
    parser.add_argument("--timeout", type=int, default=1200)
    args = parser.parse_args()
    try:
        manifest = _read_json(args.manifest)
        print("Checking the canonical DKB source registry...", flush=True)
        registry = load_canonical_registry()
        source = validate_manifest(manifest, registry)
        selected = parse_pages(args.pages, manifest["page_count"], manifest["pages"])
        result = run_batch(
            manifest_path=args.manifest,
            page_text_dir=args.page_text_dir,
            output_dir=args.output_dir,
            pages=selected,
            registry=registry,
            client=OllamaClient(base_url=args.base_url, model=args.model, timeout=args.timeout),
        )
    except (BatchError, SemanticExtractionError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
