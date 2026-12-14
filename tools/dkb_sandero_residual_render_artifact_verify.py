from __future__ import annotations

import hashlib
import json
import zipfile
from pathlib import Path, PurePosixPath

ARTIFACT_SHA256 = "d343c521f836ed38fe2c005eb55460cc242e916d2d50e654f8c42667cd91e4f6"
MANIFEST_SHA256 = "a1b4914e003d9473760fd31b15bc7dac18ee9aa8bab92db44662ccc9f7951cb9"
PACKAGE_ID = "sandero_brochure_residual_pages_8_10_20261214_001"
SOURCE_SHA256 = "adee5017a405a22dffaca0555b47b84b718f2166534652c9863ba2f97f325f97"
RUN_ID = 49400200028
HEAD_SHA = "36eacf0a268cffd4cacf4838ed4e2399d11a175e"
PAGES = (8, 9, 10)
PNG_SIGNATURE = b"\\x89PNG\\r\\n\\x1a\\n"


class VerificationError(ValueError):
    pass


def valid_png_signature(data: bytes) -> bool:
    return data.startswith(PNG_SIGNATURE)


def verify_artifact(path: Path) -> dict:
    if not path.is_file() or path.is_symlink():
        raise VerificationError("Artifact must be a regular non-symlink file")
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != ARTIFACT_SHA256:
        raise VerificationError("Artifact archive digest mismatch")
    with zipfile.ZipFile(path) as archive:
        names = archive.namelist()
        expected = {"render-manifest.json"} | {f"pages/page-{p:03}.png" for p in PAGES}
        if len(names) != len(set(names)) or set(names) != expected:
            raise VerificationError("Unexpected, duplicate or missing archive entries")
        if any(PurePosixPath(n).is_absolute() or ".." in PurePosixPath(n).parts for n in names):
            raise VerificationError("Unsafe archive path")
        manifest_bytes = archive.read("render-manifest.json")
        if hashlib.sha256(manifest_bytes).hexdigest() != MANIFEST_SHA256:
            raise VerificationError("Manifest digest mismatch")
        manifest = json.loads(manifest_bytes)
        if manifest.get("package_id") != PACKAGE_ID:
            raise VerificationError("Package identity mismatch")
        source = manifest.get("source", {})
        runtime = manifest.get("runtime", {})
        operation = manifest.get("operation", {})
        if source.get("sha256") != SOURCE_SHA256 or source.get("page_count") != 21:
            raise VerificationError("Source identity mismatch")
        if runtime.get("github_run_id") != str(RUN_ID) or runtime.get("github_sha") != HEAD_SHA:
            raise VerificationError("Run identity mismatch")
        if operation.get("rendered_pages") != list(PAGES) or operation.get("text_extraction_performed") or operation.get("ocr_performed"):
            raise VerificationError("Operation contract mismatch")
        page_records = manifest.get("pages", [])
        if [p.get("physical_page") for p in page_records] != list(PAGES):
            raise VerificationError("Page manifest mismatch")
        for record in page_records:
            data = archive.read(record["image_path"])
            if not valid_png_signature(data):
                raise VerificationError("Invalid PNG signature")
            if hashlib.sha256(data).hexdigest() != record["image_sha256"] or len(data) != record["image_size_bytes"]:
                raise VerificationError("Page digest or size mismatch")
    return {"status": "verified", "pages": list(PAGES), "artifact_sha256": ARTIFACT_SHA256}
