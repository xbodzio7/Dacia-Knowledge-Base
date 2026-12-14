from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
from pathlib import Path

SOURCE_PATH = "PDF/Broszury/DACIA SANDERO broszura 20260202.pdf"
SOURCE_SHA256 = "adee5017a405a22dffaca0555b47b84b718f2166534652c9863ba2f97f325f97"
PAGES = (8, 9, 10)
PACKAGE_ID = "sandero_brochure_residual_pages_8_10_20261214_001"


def render(source: Path, output: Path) -> dict:
    if source.as_posix() != SOURCE_PATH or not source.is_file() or source.is_symlink():
        raise ValueError("Only the registered regular Sandero brochure source is accepted")
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    if digest != SOURCE_SHA256:
        raise ValueError("Registered Sandero source SHA-256 mismatch")
    info = subprocess.run(["pdfinfo", str(source)], check=True, capture_output=True, text=True).stdout
    match = re.search(r"^Pages:\s+(\d+)\s*$", info, re.M)
    if not match or int(match.group(1)) != 21:
        raise ValueError("Expected exactly 21 pages")
    version = subprocess.run(["pdftoppm", "-v"], check=True, capture_output=True, text=True)
    renderer = (version.stderr or version.stdout).strip().splitlines()[0]
    page_dir = output / "pages"
    page_dir.mkdir(parents=True, exist_ok=True)
    records = []
    for page in PAGES:
        prefix = page_dir / f"page-{page:03d}"
        subprocess.run(["pdftoppm", "-f", str(page), "-l", str(page), "-singlefile", "-png", "-r", "120", str(source), str(prefix)], check=True, capture_output=True, text=True)
        image = prefix.with_suffix(".png")
        data = image.read_bytes()
        if not data.startswith(b"\\x89PNG\\r\\n\\x1a\\n"):
            raise ValueError(f"Page {page} did not render as PNG")
        records.append({"physical_page": page, "image_path": image.relative_to(output).as_posix(), "image_sha256": hashlib.sha256(data).hexdigest(), "image_size_bytes": len(data), "render_dpi": 120})
    manifest = {
        "schema_version": 1, "kind": "sandero_brochure_residual_render_only_receipt", "package_id": PACKAGE_ID,
        "source": {"path": SOURCE_PATH, "sha256": digest, "page_count": 21},
        "operation": {"type": "render_only", "text_extraction_performed": False, "ocr_performed": False, "renderer": renderer, "rendered_pages": list(PAGES), "render_dpi": 120},
        "runtime": {"github_run_id": os.getenv("GITHUB_RUN_ID"), "github_run_attempt": os.getenv("GITHUB_RUN_ATTEMPT"), "github_sha": os.getenv("GITHUB_SHA"), "github_ref": os.getenv("GITHUB_REF"), "runner_os": os.getenv("RUNNER_OS"), "python_version": os.sys.version.split()[0]},
        "pages": records
    }
    output.mkdir(parents=True, exist_ok=True)
    (output / "render-manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", required=True)
    parser.add_argument("--output-dir", required=True, type=Path)
    args = parser.parse_args()
    result = render(Path(args.source), args.output_dir)
    print(json.dumps({"status": "success", "pages": result["operation"]["rendered_pages"]}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
