#!/usr/bin/env python3
"""Per-page PDF text extraction, rendering and OCR for the DKB evidence workflow."""

from __future__ import annotations

import argparse
import json
import os
import platform
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable, Sequence


Runner = Callable[..., subprocess.CompletedProcess[str]]
OCR_LANGUAGES = "pol+eng"
MIN_SUSPICIOUS_OCR_CHARS = 20
SHORT_OCR_SOURCE_THRESHOLD = 100


def _run(runner: Runner, command: Sequence[str], timeout: int = 180) -> subprocess.CompletedProcess[str]:
    return runner(
        list(command),
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
    )


def _version(runner: Runner, command: Sequence[str]) -> str:
    try:
        result = _run(runner, command, timeout=30)
    except Exception as exc:  # noqa: BLE001 - record tool metadata failure in manifest
        return f"unavailable: {type(exc).__name__}: {exc}"
    value = (result.stdout or result.stderr or "").strip().splitlines()
    return value[0] if value else f"unavailable (exit {result.returncode})"


def _language_list(runner: Runner) -> list[str]:
    try:
        result = _run(runner, ["tesseract", "--list-langs"], timeout=30)
    except Exception:
        return []
    lines = (result.stdout or result.stderr or "").splitlines()
    return sorted(line.strip() for line in lines[1:] if line.strip())


def _write_text(path: Path, value: str = "") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(value, encoding="utf-8")


def analyze_pages(
    source: Path,
    output_dir: Path,
    start_page: int,
    end_page: int,
    runner: Runner = subprocess.run,
) -> tuple[dict, int]:
    if start_page < 1 or end_page < start_page or end_page - start_page + 1 > 25:
        raise ValueError("page range must be 1-based, ordered and no longer than 25 pages")
    if not source.is_file():
        raise FileNotFoundError(source)

    pages_dir = output_dir / "pages"
    pages_dir.mkdir(parents=True, exist_ok=True)
    page_results: list[dict] = []
    failed_operations: list[str] = []
    expected_count = end_page - start_page + 1

    for page_number in range(start_page, end_page + 1):
        stem = f"page-{page_number:03d}"
        image_path = pages_dir / f"{stem}.png"
        extracted_path = pages_dir / f"{stem}-extracted.txt"
        ocr_path = pages_dir / f"{stem}-ocr.txt"
        extraction_error_path = pages_dir / f"{stem}-extraction.stderr.txt"
        ocr_error_path = pages_dir / f"{stem}-ocr.stderr.txt"
        render_error_path = pages_dir / f"{stem}-render.stderr.txt"

        _write_text(extracted_path)
        _write_text(ocr_path)
        extraction_status = "failed"
        render_status = "failed"
        ocr_status = "skipped_no_image"
        extraction_stderr = ""
        render_stderr = ""
        ocr_stderr = ""

        try:
            extraction = _run(
                runner,
                [
                    "pdftotext", "-f", str(page_number), "-l", str(page_number),
                    "-layout", "-enc", "UTF-8", str(source), str(extracted_path),
                ],
            )
            extraction_stderr = extraction.stderr or ""
            if extraction.returncode == 0 and extracted_path.is_file():
                extraction_status = "success" if extracted_path.read_text(encoding="utf-8").strip() else "empty"
            else:
                extraction_status = "failed"
        except Exception as exc:  # noqa: BLE001 - continue and preserve page status
            extraction_stderr = f"{type(exc).__name__}: {exc}"
        if extraction_status == "failed":
            failed_operations.append(f"page {page_number}: text extraction")
            _write_text(extraction_error_path, extraction_stderr or "pdftotext failed without stderr")
        elif extraction_stderr.strip():
            _write_text(extraction_error_path, extraction_stderr)

        try:
            render = _run(
                runner,
                [
                    "pdftoppm", "-f", str(page_number), "-l", str(page_number),
                    "-singlefile", "-png", "-r", "110", str(source),
                    str(pages_dir / stem),
                ],
            )
            render_stderr = render.stderr or ""
            if render.returncode == 0 and image_path.is_file() and image_path.stat().st_size > 0:
                render_status = "success"
            else:
                render_status = "failed"
        except Exception as exc:  # noqa: BLE001 - continue and preserve page status
            render_stderr = f"{type(exc).__name__}: {exc}"
        if render_status == "failed":
            failed_operations.append(f"page {page_number}: image rendering")
            _write_text(render_error_path, render_stderr or "pdftoppm failed without stderr")
        elif render_stderr.strip():
            _write_text(render_error_path, render_stderr)

        if render_status == "success":
            try:
                ocr = _run(
                    runner,
                    [
                        "tesseract", str(image_path), "stdout",
                        "-l", OCR_LANGUAGES, "--psm", "3",
                    ],
                )
                ocr_stderr = ocr.stderr or ""
                _write_text(ocr_path, ocr.stdout or "")
                if ocr.returncode == 0:
                    ocr_text = ocr_path.read_text(encoding="utf-8")
                    ocr_status = "success" if ocr_text.strip() else "empty"
                else:
                    ocr_status = "failed"
            except Exception as exc:  # noqa: BLE001 - preserve failure and continue
                ocr_stderr = f"{type(exc).__name__}: {exc}"
                ocr_status = "failed"
            if ocr_status == "failed":
                failed_operations.append(f"page {page_number}: OCR")
                _write_text(ocr_error_path, ocr_stderr or "tesseract failed without stderr")
            elif ocr_stderr.strip():
                _write_text(ocr_error_path, ocr_stderr)
        else:
            _write_text(ocr_error_path, "OCR not run because page rendering failed")

        extracted_text = extracted_path.read_text(encoding="utf-8")
        ocr_text = ocr_path.read_text(encoding="utf-8")
        warnings: list[str] = []
        if not extracted_text.strip() and not ocr_text.strip():
            warnings.append("both_text_outputs_empty")
        if len(extracted_text.strip()) >= SHORT_OCR_SOURCE_THRESHOLD and len(ocr_text.strip()) < MIN_SUSPICIOUS_OCR_CHARS:
            warnings.append("ocr_suspiciously_short")
        combined_text = extracted_text + ocr_text
        replacement_count = combined_text.count("\ufffd")
        if replacement_count >= 3 or (combined_text and replacement_count / len(combined_text) >= 0.01):
            warnings.append("high_replacement_character_ratio")
        control_character_counts: dict[str, int] = {}
        for char in combined_text:
            if ord(char) < 32 and char not in "\n\r\t\f":
                code_point = f"U+{ord(char):04X}"
                control_character_counts[code_point] = control_character_counts.get(code_point, 0) + 1
        control_count = sum(control_character_counts.values())
        if control_count >= 3 or (combined_text and control_count / len(combined_text) >= 0.01):
            warnings.append("unexpected_control_characters")

        record = {
            "page_number": page_number,
            "image_file": image_path.relative_to(output_dir).as_posix() if render_status == "success" else None,
            "extracted_text_file": extracted_path.relative_to(output_dir).as_posix(),
            "ocr_text_file": ocr_path.relative_to(output_dir).as_posix(),
            "extraction_stderr_file": extraction_error_path.relative_to(output_dir).as_posix() if extraction_error_path.exists() else None,
            "render_stderr_file": render_error_path.relative_to(output_dir).as_posix() if render_error_path.exists() else None,
            "ocr_stderr_file": ocr_error_path.relative_to(output_dir).as_posix() if ocr_error_path.exists() else None,
            "extraction_status": extraction_status,
            "render_status": render_status,
            "ocr_status": ocr_status,
            "extracted_text_characters": len(extracted_text),
            "ocr_text_characters": len(ocr_text),
            "unexpected_control_characters": control_character_counts,
            "warnings": warnings,
        }
        page_results.append(record)

        print(f"===== PAGE {page_number:03d} / TEXT EXTRACTION ({extraction_status}) BEGIN =====", flush=True)
        extraction_token = f"dkb_extract_{page_number}_{os.environ.get('RUN_ID', 'local')}"
        print(f"::stop-commands::{extraction_token}", flush=True)
        print(extracted_text if extracted_text else "[EMPTY TEXT EXTRACTION]", flush=True)
        print(f"::{extraction_token}::", flush=True)
        print(f"===== PAGE {page_number:03d} / TEXT EXTRACTION END =====", flush=True)
        print(f"===== PAGE {page_number:03d} / OCR {OCR_LANGUAGES} ({ocr_status}) BEGIN =====", flush=True)
        ocr_token = f"dkb_ocr_{page_number}_{os.environ.get('RUN_ID', 'local')}"
        print(f"::stop-commands::{ocr_token}", flush=True)
        print(ocr_text if ocr_text else "[EMPTY OCR OUTPUT]", flush=True)
        print(f"::{ocr_token}::", flush=True)
        print(f"===== PAGE {page_number:03d} / OCR END =====", flush=True)
        if warnings:
            print(f"PAGE {page_number:03d} WARNINGS: {', '.join(warnings)}", flush=True)
        for error_label, error_text in (
            ("EXTRACTION STDERR", extraction_stderr),
            ("RENDER STDERR", render_stderr),
            ("OCR STDERR", ocr_stderr),
        ):
            if error_text.strip():
                error_token = f"dkb_error_{page_number}_{error_label.split()[0].lower()}_{os.environ.get('RUN_ID', 'local')}"
                print(f"PAGE {page_number:03d} {error_label} BEGIN", flush=True)
                print(f"::stop-commands::{error_token}", flush=True)
                print(error_text, flush=True)
                print(f"::{error_token}::", flush=True)
                print(f"PAGE {page_number:03d} {error_label} END", flush=True)

    rendered_count = sum(1 for item in page_results if item["image_file"])
    extracted_file_count = sum(1 for item in page_results if Path(output_dir / item["extracted_text_file"]).is_file())
    ocr_file_count = sum(1 for item in page_results if Path(output_dir / item["ocr_text_file"]).is_file())
    extracted_count = sum(1 for item in page_results if item["extraction_status"] in {"success", "empty"})
    ocr_count = sum(1 for item in page_results if item["ocr_status"] in {"success", "empty"})
    languages = _language_list(runner)
    required_languages_available = set(OCR_LANGUAGES.split("+")).issubset(set(languages))
    if not required_languages_available:
        failed_operations.append("required Tesseract language data missing")
    manifest = {
        "schema_version": 2,
        "analysis_method": "per_page_text_extraction_plus_ocr",
        "repository": os.environ.get("GITHUB_REPOSITORY"),
        "source_path": os.environ.get("SOURCE_PATH", str(source)),
        "source_sha256": os.environ.get("EXPECTED_SHA256", "").lower() or None,
        "source_commit_sha": os.environ.get("SOURCE_COMMIT"),
        "source_ref": os.environ.get("SOURCE_REF"),
        "event": os.environ.get("EVENT_NAME"),
        "workflow_run_id": os.environ.get("RUN_ID"),
        "workflow_run_attempt": os.environ.get("RUN_ATTEMPT"),
        "expected_page_count": expected_count,
        "extracted_page_count": extracted_count,
        "extracted_output_file_count": extracted_file_count,
        "rendered_page_count": rendered_count,
        "ocr_page_count": ocr_count,
        "ocr_output_file_count": ocr_file_count,
        "page_count_complete": len(page_results) == expected_count and extracted_file_count == expected_count and rendered_count == expected_count and ocr_file_count == expected_count,
        "page_range": {"start": start_page, "end": end_page},
        "selected_page_range": {"start": start_page, "end": end_page},
        "range_wide_extraction_status": os.environ.get("RANGE_EXTRACTION_STATUS", "not_recorded"),
        "page_text_characters": [item["extracted_text_characters"] for item in page_results],
        "rendered_files": [item["image_file"].split("/")[-1] for item in page_results if item["image_file"]],
        "python_version": platform.python_version(),
        "ocr": {
            "engine": "Tesseract",
            "version": _version(runner, ["tesseract", "--version"]),
            "languages": OCR_LANGUAGES.split("+"),
            "required_languages_available": required_languages_available,
            "installed_languages": languages,
            "engine_package_version": "5.3.4-1build5",
            "language_data_packages": {
                "tesseract-ocr-eng": "1:4.1.0-2",
                "tesseract-ocr-pol": "1:4.1.0-2",
            },
            "page_segmentation_mode": 3,
        },
        "tools": {
            "pdftotext": _version(runner, ["pdftotext", "-v"]),
            "pdfinfo": _version(runner, ["pdfinfo", "-v"]),
            "pdftoppm": _version(runner, ["pdftoppm", "-v"]),
            "python": platform.python_version(),
        },
        "pdftotext_version": _version(runner, ["pdftotext", "-v"]),
        "pdfinfo_version": _version(runner, ["pdfinfo", "-v"]),
        "tesseract_version": _version(runner, ["tesseract", "--version"]),
        "pages": page_results,
        "failed_operations": failed_operations,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "limitations": [
            "Text extraction and OCR are machine-generated candidates, not verified source facts.",
            "OCR can misread tables, symbols, footnotes, values and equipment markers; human visual review remains required.",
            "Text extraction and OCR are stored separately and neither replaces the other.",
            "An empty page output is retained and recorded; it is not silently removed.",
            "No source, master data, report, project state or repository file is modified by this analysis helper.",
        ],
    }
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "analysis-manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print("===== ANALYSIS MANIFEST SUMMARY BEGIN =====", flush=True)
    print(json.dumps(manifest, ensure_ascii=False, indent=2), flush=True)
    print("===== ANALYSIS MANIFEST SUMMARY END =====", flush=True)

    complete = manifest["page_count_complete"]
    return manifest, 1 if failed_operations or not complete or not manifest["ocr"]["required_languages_available"] else 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--start-page", required=True, type=int)
    parser.add_argument("--end-page", required=True, type=int)
    args = parser.parse_args()
    try:
        _, status = analyze_pages(args.source, args.output_dir, args.start_page, args.end_page)
    except Exception as exc:  # noqa: BLE001 - CLI boundary
        print(f"PDF analysis failed before page processing: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2
    return status


if __name__ == "__main__":
    raise SystemExit(main())
