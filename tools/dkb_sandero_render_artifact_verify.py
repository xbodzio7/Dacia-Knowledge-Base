from __future__ import annotations

import argparse
import hashlib
import json
import zipfile
from pathlib import Path, PurePosixPath
from typing import Any

PACKAGE_ID = "sandero_brochure_visual_inventory_and_source_to_master_reconciliation_20261214_001"
SOURCE_PATH = "PDF/Broszury/DACIA SANDERO broszura 20260202.pdf"
SOURCE_SHA256 = "adee5017a405a22dffaca0555b47b84b718f2166534652c9863ba2f97f325f97"
RENDER_RUN_ID = 49357596162
ARTIFACT_ID = 16794175734
ARTIFACT_NAME = "sandero-brochure-render-only-49357596162"
ARTIFACT_SHA256 = "a6edb94a045de5491ffb6effb1231ce9021cf0671d143c5790b9ed9a4b053b52"
MANIFEST_SHA256 = "50e736c2e8fac966ab2638d4db9532287e4413fe1857cb442ac4d4fc2252e5ef"
EXPECTED_PAGES = tuple(range(1, 8)) + tuple(range(11, 16)) + (20, 21)
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


class ArtifactVerificationError(ValueError):
    """Raised when the retained Sandero render artifact violates its contract."""


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def verify_artifact(archive_path: Path) -> dict[str, Any]:
    if not archive_path.is_file() or archive_path.is_symlink():
        raise ArtifactVerificationError("Artifact must be a regular, non-symlink ZIP file")
    archive_bytes = archive_path.read_bytes()
    archive_sha = _sha256(archive_bytes)
    if archive_sha != ARTIFACT_SHA256:
        raise ArtifactVerificationError(
            f"Artifact ZIP SHA-256 mismatch: expected {ARTIFACT_SHA256}, got {archive_sha}"
        )

    try:
        with zipfile.ZipFile(archive_path) as archive:
            names = archive.namelist()
            if len(names) != len(set(names)):
                raise ArtifactVerificationError("Artifact contains duplicate ZIP entry names")
            if any(PurePosixPath(name).is_absolute() or ".." in PurePosixPath(name).parts for name in names):
                raise ArtifactVerificationError("Artifact contains an unsafe ZIP entry path")
            expected_names = {"render-manifest.json"} | {
                f"pages/page-{page:03d}.png" for page in EXPECTED_PAGES
            }
            if set(names) != expected_names:
                raise ArtifactVerificationError("Artifact entry set does not match the fixed 14-page allowlist")
            manifest_bytes = archive.read("render-manifest.json")
            manifest_sha = _sha256(manifest_bytes)
            if manifest_sha != MANIFEST_SHA256:
                raise ArtifactVerificationError(
                    f"Manifest SHA-256 mismatch: expected {MANIFEST_SHA256}, got {manifest_sha}"
                )
            manifest = json.loads(manifest_bytes.decode("utf-8"))
            if not isinstance(manifest, dict):
                raise ArtifactVerificationError("Manifest root must be a JSON object")
            if manifest.get("schema_version") != 1 or manifest.get("kind") != "sandero_brochure_render_only_receipt":
                raise ArtifactVerificationError("Unexpected manifest schema or kind")
            if manifest.get("package_id") != PACKAGE_ID:
                raise ArtifactVerificationError("Package identity mismatch")
            source = manifest.get("source")
            if not isinstance(source, dict) or (
                source.get("path"), source.get("sha256"), source.get("page_count")
            ) != (SOURCE_PATH, SOURCE_SHA256, 21):
                raise ArtifactVerificationError("Registered source identity mismatch")
            operation = manifest.get("operation")
            if not isinstance(operation, dict):
                raise ArtifactVerificationError("Manifest operation block is missing")
            if operation.get("type") != "render_only" or operation.get("text_extraction_performed") is not False or operation.get("ocr_performed") is not False:
                raise ArtifactVerificationError("Artifact is not a render-only, no-OCR operation")
            if operation.get("rendered_pages") != list(EXPECTED_PAGES):
                raise ArtifactVerificationError("Rendered page list differs from the fixed allowlist")
            pages = manifest.get("pages")
            if not isinstance(pages, list) or len(pages) != len(EXPECTED_PAGES):
                raise ArtifactVerificationError("Manifest must contain exactly 14 page records")

            verified_pages = []
            for record, page in zip(pages, EXPECTED_PAGES, strict=True):
                expected_path = f"pages/page-{page:03d}.png"
                if not isinstance(record, dict) or (
                    record.get("physical_page"), record.get("image_path"), record.get("render_dpi")
                ) != (page, expected_path, 120):
                    raise ArtifactVerificationError(f"Page {page} record identity mismatch")
                image = archive.read(expected_path)
                digest = _sha256(image)
                if not image.startswith(PNG_SIGNATURE):
                    raise ArtifactVerificationError(f"Page {page} is not a PNG image")
                if record.get("image_sha256") != digest or record.get("image_size_bytes") != len(image):
                    raise ArtifactVerificationError(f"Page {page} image integrity mismatch")
                verified_pages.append({
                    "physical_page": page,
                    "image_path": expected_path,
                    "image_sha256": digest,
                    "image_size_bytes": len(image),
                })
    except (zipfile.BadZipFile, KeyError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ArtifactVerificationError(f"Artifact ZIP/manifest cannot be read: {exc}") from exc

    return {
        "schema_version": 1,
        "status": "verified",
        "package_id": PACKAGE_ID,
        "workflow_run_id": RENDER_RUN_ID,
        "artifact_id": ARTIFACT_ID,
        "artifact_name": ARTIFACT_NAME,
        "artifact_sha256": archive_sha,
        "manifest_sha256": manifest_sha,
        "source_path": SOURCE_PATH,
        "source_sha256": SOURCE_SHA256,
        "expected_page_count": 21,
        "rendered_pages": list(EXPECTED_PAGES),
        "verified_page_count": len(verified_pages),
        "pages": verified_pages,
        "text_extraction_performed": False,
        "ocr_performed": False,
        "verification": "exact_archive_manifest_page_allowlist_png_signature_and_per_page_sha256",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify the fixed Sandero render artifact and its page-level integrity.")
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--receipt", type=Path, required=True)
    args = parser.parse_args()
    result = verify_artifact(args.archive)
    args.receipt.parent.mkdir(parents=True, exist_ok=True)
    args.receipt.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": result["status"], "verified_pages": result["verified_page_count"],
                      "artifact_sha256": result["artifact_sha256"], "receipt": str(args.receipt)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
