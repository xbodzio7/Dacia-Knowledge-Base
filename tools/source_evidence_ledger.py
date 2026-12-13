from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path
from typing import Any


HEX_SHA256 = re.compile(r"^[0-9a-f]{64}$")
EVIDENCE_REQUIRED = {
    "evidence_id", "candidate_ids", "disposition", "source_code",
    "source_path", "source_sha256", "pdf_physical_page_index",
    "printed_page", "source_section", "exact_source_text",
    "configuration_code", "attribute_code", "value", "unit",
    "interpretation", "prior_master_match", "import_spec_path",
    "import_row_code", "master_record_id",
}
IMPORTED_REQUIRED = {
    "id", "code", "configuration_code", "attribute_code", "value",
    "source_page", "printed_page", "import_spec_path",
}


class EvidenceLedgerError(ValueError):
    """Raised when an evidence report cannot be reconciled to its imports."""


def _read_json(path: Path) -> dict[str, Any]:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise EvidenceLedgerError(f"cannot read JSON {path}: {exc}") from exc
    if not isinstance(payload, dict):
        raise EvidenceLedgerError(f"expected a JSON object: {path}")
    return payload


def _read_csv(path: Path) -> list[dict[str, str]]:
    try:
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            return list(csv.DictReader(handle))
    except OSError as exc:
        raise EvidenceLedgerError(f"cannot read CSV {path}: {exc}") from exc


def _required(record: dict[str, Any], keys: set[str], label: str) -> None:
    missing = sorted(key for key in keys if key not in record)
    if missing:
        raise EvidenceLedgerError(f"{label} is missing required fields: {missing}")


def _safe_repo_path(repository: Path, raw_path: Any, label: str) -> Path:
    if not isinstance(raw_path, str) or not raw_path.strip():
        raise EvidenceLedgerError(f"{label} must be a non-empty repository path")
    path = (repository / raw_path).resolve()
    root = repository.resolve()
    if path != root and root not in path.parents:
        raise EvidenceLedgerError(f"{label} escapes the repository: {raw_path}")
    if not path.is_file():
        raise EvidenceLedgerError(f"{label} does not exist: {raw_path}")
    return path


def _normalise_text(value: str) -> str:
    return " ".join(value.split())


def validate_report(repository: Path, report_path: Path) -> dict[str, int | str]:
    """Validate a completed evidence report against specs and canonical master rows.

    The report is intentionally a durable package receipt, not a second source
    registry. Source identity and import semantics are resolved through the
    repository's canonical registries and existing importer.
    """
    repository = repository.resolve()
    report = _read_json(report_path)
    if report.get("status") not in {"complete", "completed"}:
        raise EvidenceLedgerError("only completed evidence reports can pass this gate")

    source = report.get("source")
    if not isinstance(source, dict):
        raise EvidenceLedgerError("report.source must be an object")
    source_code = source.get("source_code")
    source_path = source.get("file_path")
    source_sha = source.get("sha256")
    if not isinstance(source_code, str) or not source_code:
        raise EvidenceLedgerError("report.source.source_code is required")
    if not isinstance(source_path, str) or not source_path:
        raise EvidenceLedgerError("report.source.file_path is required")
    if not isinstance(source_sha, str) or not HEX_SHA256.fullmatch(source_sha):
        raise EvidenceLedgerError("report.source.sha256 must be a lowercase SHA-256")

    registered_sources = [
        row for row in _read_csv(repository / "data/master/sources.csv")
        if row.get("code") == source_code
    ]
    if len(registered_sources) != 1:
        raise EvidenceLedgerError(f"expected exactly one registered source: {source_code}")
    registered = registered_sources[0]
    if registered.get("status") != "active":
        raise EvidenceLedgerError(f"source is not active: {source_code}")
    if registered.get("file_path") != source_path or registered.get("sha256") != source_sha:
        raise EvidenceLedgerError(f"report source identity differs from registry: {source_code}")

    evidence_records = report.get("accepted_evidence_records")
    imported_records = report.get("imported_records")
    if not isinstance(evidence_records, list) or not evidence_records:
        raise EvidenceLedgerError("accepted_evidence_records must be a non-empty list")
    if not isinstance(imported_records, list) or not imported_records:
        raise EvidenceLedgerError("imported_records must be a non-empty list")

    evidence_by_code: dict[str, dict[str, Any]] = {}
    evidence_ids: set[str] = set()
    for index, evidence in enumerate(evidence_records, start=1):
        label = f"accepted_evidence_records[{index}]"
        if not isinstance(evidence, dict):
            raise EvidenceLedgerError(f"{label} must be an object")
        _required(evidence, EVIDENCE_REQUIRED, label)
        if evidence["disposition"] != "accepted":
            raise EvidenceLedgerError(f"{label} is not accepted")
        evidence_id = evidence["evidence_id"]
        if not isinstance(evidence_id, str) or not evidence_id or evidence_id in evidence_ids:
            raise EvidenceLedgerError(f"{label}.evidence_id is empty or duplicated")
        evidence_ids.add(evidence_id)
        if evidence["source_code"] != source_code:
            raise EvidenceLedgerError(f"{label} references a different source")
        if evidence["source_path"] != source_path or evidence["source_sha256"] != source_sha:
            raise EvidenceLedgerError(f"{label} source identity differs from report.source")
        if not isinstance(evidence["candidate_ids"], list) or not evidence["candidate_ids"]:
            raise EvidenceLedgerError(f"{label}.candidate_ids must be non-empty")
        if len(evidence["candidate_ids"]) != len(set(evidence["candidate_ids"])):
            raise EvidenceLedgerError(f"{label}.candidate_ids contains duplicates")
        if any(not isinstance(item, str) or not HEX_SHA256.fullmatch(item)
               for item in evidence["candidate_ids"]):
            raise EvidenceLedgerError(f"{label}.candidate_ids contains an invalid candidate ID")
        if not isinstance(evidence["pdf_physical_page_index"], int) or evidence["pdf_physical_page_index"] < 1:
            raise EvidenceLedgerError(f"{label}.pdf_physical_page_index must be positive")
        if not isinstance(evidence["printed_page"], int) or evidence["printed_page"] < 0:
            raise EvidenceLedgerError(f"{label}.printed_page must be non-negative")
        for field in ("source_section", "exact_source_text", "configuration_code",
                      "attribute_code", "interpretation", "prior_master_match",
                      "import_row_code"):
            if not isinstance(evidence[field], str) or not evidence[field].strip():
                raise EvidenceLedgerError(f"{label}.{field} must be non-empty")
        if not isinstance(evidence["master_record_id"], int) or evidence["master_record_id"] < 1:
            raise EvidenceLedgerError(f"{label}.master_record_id must be positive")
        spec_path = _safe_repo_path(repository, evidence["import_spec_path"], f"{label}.import_spec_path")
        if evidence["import_row_code"] in evidence_by_code:
            raise EvidenceLedgerError(f"duplicate evidence mapping for import row {evidence['import_row_code']}")
        evidence_by_code[evidence["import_row_code"]] = evidence

    imported_by_code: dict[str, dict[str, Any]] = {}
    imported_ids: set[int] = set()
    for index, imported in enumerate(imported_records, start=1):
        label = f"imported_records[{index}]"
        if not isinstance(imported, dict):
            raise EvidenceLedgerError(f"{label} must be an object")
        _required(imported, IMPORTED_REQUIRED, label)
        code = imported["code"]
        record_id = imported["id"]
        if not isinstance(code, str) or not code or code in imported_by_code:
            raise EvidenceLedgerError(f"{label}.code is empty or duplicated")
        if not isinstance(record_id, int) or record_id < 1 or record_id in imported_ids:
            raise EvidenceLedgerError(f"{label}.id is invalid or duplicated")
        imported_ids.add(record_id)
        imported_by_code[code] = imported

    if set(evidence_by_code) != set(imported_by_code):
        missing_imports = sorted(set(evidence_by_code) - set(imported_by_code))
        unreferenced_imports = sorted(set(imported_by_code) - set(evidence_by_code))
        raise EvidenceLedgerError(
            "accepted-evidence/import bijection failed; "
            f"missing imported rows={missing_imports}, unreferenced imports={unreferenced_imports}"
        )

    # Reuse the canonical declarative importer for source/configuration, semantic,
    # identifier and master-row checks. Do not duplicate its rules here.
    tools_path = str(repository / "tools")
    if tools_path not in sys.path:
        sys.path.insert(0, tools_path)
    try:
        import import_configuration_values as importer
    except ImportError as exc:
        raise EvidenceLedgerError(f"cannot load canonical configuration importer: {exc}") from exc

    spec_cache: dict[str, tuple[dict[str, Any], dict[str, dict[str, str]]]] = {}
    for import_code, evidence in evidence_by_code.items():
        spec_path = _safe_repo_path(repository, evidence["import_spec_path"], "import_spec_path")
        spec_key = str(spec_path.relative_to(repository))
        if spec_key not in spec_cache:
            spec = importer.load_spec(spec_path)
            plan = importer.verify_import(repository, spec)
            if plan.missing_rows:
                raise EvidenceLedgerError(f"completed report references unapplied import rows in {spec_key}")
            expected_rows = importer.build_expected_rows(repository, spec)
            spec_cache[spec_key] = (spec, {row["code"]: row for row in expected_rows})
        spec, expected_by_code = spec_cache[spec_key]
        expected = expected_by_code.get(import_code)
        if expected is None:
            raise EvidenceLedgerError(f"evidence maps to no row in its import spec: {import_code}")
        imported = imported_by_code[import_code]
        if evidence["attribute_code"] != spec.attribute_code:
            raise EvidenceLedgerError(f"evidence attribute differs from import spec: {import_code}")
        if evidence["pdf_physical_page_index"] != spec.source_page:
            raise EvidenceLedgerError(f"evidence physical page differs from import spec: {import_code}")
        if evidence["source_section"] != spec.source_section:
            raise EvidenceLedgerError(f"evidence section differs from import spec: {import_code}")
        if evidence["source_code"] != expected["source_code"]:
            raise EvidenceLedgerError(f"evidence source differs from import row: {import_code}")
        if evidence["configuration_code"] != expected["configuration_code"]:
            raise EvidenceLedgerError(f"evidence configuration differs from import row: {import_code}")
        if str(evidence["value"]) != expected["value"]:
            raise EvidenceLedgerError(f"evidence value differs from import row: {import_code}")
        matching_spec_rows = [
            row for row in spec.rows
            if row.configuration_code == evidence["configuration_code"]
            and row.source_code == evidence["source_code"]
            and row.value == str(evidence["value"])
        ]
        if len(matching_spec_rows) != 1:
            raise EvidenceLedgerError(f"evidence does not map to exactly one declarative spec row: {import_code}")
        if evidence["unit"] != spec.unit:
            raise EvidenceLedgerError(f"evidence unit differs from import spec: {import_code}")
        source_excerpt = matching_spec_rows[0].source_text
        if _normalise_text(source_excerpt) not in _normalise_text(evidence["exact_source_text"]):
            raise EvidenceLedgerError(f"import source excerpt is not anchored in accepted evidence: {import_code}")
        if evidence["master_record_id"] != int(expected["id"]):
            raise EvidenceLedgerError(f"evidence master ID differs from canonical import row: {import_code}")
        if imported["id"] != int(expected["id"]) or imported["code"] != expected["code"]:
            raise EvidenceLedgerError(f"reported imported identity differs from canonical row: {import_code}")
        for field in ("configuration_code", "attribute_code", "value"):
            if str(imported[field]) != str(expected[field]):
                raise EvidenceLedgerError(f"reported imported {field} differs from canonical row: {import_code}")
        if imported["import_spec_path"] != spec_key:
            raise EvidenceLedgerError(f"reported import spec path differs from evidence mapping: {import_code}")
        if imported["source_page"] != spec.source_page or imported["printed_page"] != evidence["printed_page"]:
            raise EvidenceLedgerError(f"reported page mapping differs from evidence/spec: {import_code}")

    expected_codes = {
        code for _, rows in spec_cache.values() for code in rows
    }
    if expected_codes != set(imported_by_code):
        raise EvidenceLedgerError(
            "import specs contain rows outside the evidence bijection; "
            f"unmapped spec rows={sorted(expected_codes - set(imported_by_code))}"
        )

    return {
        "report_id": str(report.get("report_id", "")),
        "accepted_evidence_records": len(evidence_records),
        "imported_records": len(imported_records),
        "import_specs": len(spec_cache),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate accepted source evidence against canonical import rows.")
    parser.add_argument("--report", required=True, help="Repository-relative or absolute completed evidence report JSON.")
    parser.add_argument("--repository", default=".", help="Repository root (default: current directory).")
    args = parser.parse_args()
    repository = Path(args.repository).resolve()
    report_path = Path(args.report)
    if not report_path.is_absolute():
        report_path = repository / report_path
    try:
        result = validate_report(repository, report_path)
    except EvidenceLedgerError as exc:
        print(f"FAIL: {exc}")
        return 1
    print(
        "PASS: {report_id}; {accepted_evidence_records} accepted evidence records, "
        "{imported_records} imported rows, {import_specs} import specs".format(**result)
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
