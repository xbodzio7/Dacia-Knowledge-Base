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
EXPECTED_PAGE_COUNT = 21
# PR #752 identifies p.16 (engine table), p.17-18 (equipment matrices),
# and p.19 (dimension drawing) as visually inspected. Multimedia/safety
# visuals are also mentioned without exact page disambiguation; exclude p.8-10.
RENDER_PAGES = tuple(range(1, 8)) + tuple(range(11, 16)) + (20, 21)
EXCLUDED_PRIOR_REVIEW_PAGES = tuple(range(8, 11)) + tuple(range(16, 20))


class RenderOnlyError(RuntimeError):
    pass


def render_selected_pages(source: Path, output_dir: Path, runner=subprocess.run) -> dict:
    if source.as_posix() != SOURCE_PATH:
        raise RenderOnlyError(f"Only the registered Sandero source is accepted: {SOURCE_PATH}")
    if not source.is_file() or source.is_symlink():
        raise RenderOnlyError("The registered source must be a regular, non-symlink file")
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    if digest != SOURCE_SHA256:
        raise RenderOnlyError(f"Source SHA-256 mismatch: expected {SOURCE_SHA256}, got {digest}")

    info = runner(["pdfinfo", str(source)], check=True, capture_output=True, text=True).stdout
    match = re.search(r"^Pages:\s+(\d+)\s*$", info, re.MULTILINE)
    if not match or int(match.group(1)) != EXPECTED_PAGE_COUNT:
        raise RenderOnlyError(f"Expected exactly {EXPECTED_PAGE_COUNT} pages in the registered source")
    version_result = runner(["pdftoppm", "-v"], check=True, capture_output=True, text=True)
    renderer_version = (version_result.stderr or version_result.stdout).strip().splitlines()[0]

    output_dir.mkdir(parents=True, exist_ok=True)
    page_dir = output_dir / "pages"
    page_dir.mkdir(exist_ok=True)
    pages = []
    for page in RENDER_PAGES:
        prefix = page_dir / f"page-{page:03d}"
        runner(
            ["pdftoppm", "-f", str(page), "-l", str(page), "-singlefile", "-png", "-r", "120", str(source), str(prefix)],
            check=True, capture_output=True, text=True,
        )
        image_path = prefix.with_suffix(".png")
        if not image_path.is_file() or image_path.stat().st_size == 0:
            raise RenderOnlyError(f"Renderer did not produce a non-empty image for page {page}")
        pages.append({
            "physical_page": page,
            "image_path": image_path.relative_to(output_dir).as_posix(),
            "image_sha256": hashlib.sha256(image_path.read_bytes()).hexdigest(),
            "image_size_bytes": image_path.stat().st_size,
            "render_dpi": 120,
        })

    manifest = {
        "schema_version": 1,
        "kind": "sandero_brochure_render_only_receipt",
        "package_id": "sandero_brochure_visual_inventory_and_source_to_master_reconciliation_20261214_001",
        "source": {
            "source_code": "src_pl_sandero_brochure_20260202",
            "path": SOURCE_PATH,
            "sha256": digest,
            "page_count": EXPECTED_PAGE_COUNT,
        },
        "operation": {
            "type": "render_only",
            "text_extraction_performed": False,
            "ocr_performed": False,
            "renderer": renderer_version,
            "command_template": "pdftoppm -f PAGE -l PAGE -singlefile -png -r 120 SOURCE OUTPUT_PREFIX",
            "rendered_pages": list(RENDER_PAGES),
            "excluded_prior_review_pages": list(EXCLUDED_PRIOR_REVIEW_PAGES),
            "exclusion_basis": "PR #752 source audit: p.16 engine table, p.17-18 equipment matrices, p.19 dimension drawing; p.8-10 conservatively excluded because multimedia/safety visuals are mentioned without exact page-level disambiguation.",
        },
        "runtime": {
            "github_run_id": os.environ.get("GITHUB_RUN_ID"),
            "github_run_attempt": os.environ.get("GITHUB_RUN_ATTEMPT"),
            "github_sha": os.environ.get("GITHUB_SHA"),
            "github_ref": os.environ.get("GITHUB_REF"),
            "runner_os": os.environ.get("RUNNER_OS"),
            "python_version": os.sys.version.split()[0],
        },
        "pages": pages,
    }
    (output_dir / "render-manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description="Render only outstanding Sandero pages; no text extraction or OCR.")
    parser.add_argument("--source", required=True)
    parser.add_argument("--output-dir", required=True)
    args = parser.parse_args()
    try:
        manifest = render_selected_pages(Path(args.source), Path(args.output_dir))
    except (OSError, subprocess.CalledProcessError, RenderOnlyError) as exc:
        raise SystemExit(str(exc)) from exc
    print(json.dumps({"status": "success", "rendered_pages": len(manifest["pages"]),
                      "page_numbers": manifest["operation"]["rendered_pages"],
                      "manifest": str(Path(args.output_dir) / "render-manifest.json")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
