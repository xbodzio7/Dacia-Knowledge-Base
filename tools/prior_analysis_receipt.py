"""Validated reuse of immutable prior cennik analysis artifacts.

This module never recomputes retained facts. It downloads the exact GitHub Actions
artifact, verifies its archive digest, extracts the retained JSON report, and
compares every retained input fingerprint with the checked-out repository tree.
"""
from __future__ import annotations

import hashlib
import io
import json
import os
import re
import urllib.request
import zipfile
from pathlib import Path
from typing import Any


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _blob_sha(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()


def parse_report_archive(archive: bytes, report_file: str) -> dict[str, Any]:
    with zipfile.ZipFile(io.BytesIO(archive)) as bundle:
        try:
            text = bundle.read(report_file).decode("utf-8")
        except KeyError as exc:
            raise ValueError(f"prior artifact is missing {report_file}") from exc
    matches = re.findall(r"```text\s*(.*?)\s*```", text, flags=re.DOTALL)
    if len(matches) != 1:
        raise ValueError("prior artifact must contain exactly one fenced text report")
    report = json.loads(matches[0])
    if not isinstance(report, dict) or report.get("status") != "pass":
        raise ValueError("prior artifact report is not a successful JSON reconciliation")
    return report


def expected_fingerprints(report: dict[str, Any], receipt: dict[str, Any]) -> dict[str, dict[str, str]]:
    expected: dict[str, dict[str, str]] = {}

    def add(path: str, values: dict[str, Any]) -> None:
        normalized = {key: str(values[key]) for key in ("sha256", "git_blob_sha") if values.get(key)}
        if not normalized:
            raise ValueError(f"fingerprint has no digest: {path}")
        previous = expected.get(path)
        if previous is not None and previous != normalized:
            raise ValueError(f"artifact contains conflicting fingerprints for {path}")
        expected[path] = normalized

    ledger = report["exact_fact_ledger"]
    for path, values in ledger["spec_fingerprints"].items():
        add(path, values)
    for path, values in ledger["master_fingerprints"].items():
        add(path, values)
    for item in report["current_master_input_fingerprints"]:
        if item.get("present"):
            add(item["path"], item)
    for source in report["page_evidence_reconciliation"]["sources"]:
        for page in source["pages"]:
            for item in page["evidence_report_fingerprints"]:
                add(item["path"], item)

    sandero = receipt["fingerprint_source"]["sandero_price_import_spec"]
    add(sandero["path"], {"git_blob_sha": sandero["git_blob_sha"]})
    return expected


def validate_live_fingerprints(root: Path, expected: dict[str, dict[str, str]]) -> list[str]:
    differences: list[str] = []
    for relative, digests in sorted(expected.items()):
        path = root / relative
        if not path.is_file():
            differences.append(f"{relative}: missing")
            continue
        data = path.read_bytes()
        actual = {"sha256": _sha256(data), "git_blob_sha": _blob_sha(data)}
        for algorithm, wanted in digests.items():
            if actual[algorithm] != wanted:
                differences.append(
                    f"{relative}: {algorithm} expected {wanted}, found {actual[algorithm]}"
                )
    return differences


class _StripAuthorizationRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Do not forward the GitHub API bearer token to artifact blob storage."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        redirected = super().redirect_request(req, fp, code, msg, headers, newurl)
        if redirected is not None:
            redirected.remove_header("Authorization")
            redirected.unredirected_hdrs.pop("Authorization", None)
        return redirected


def download_artifact(receipt: dict[str, Any]) -> bytes:
    source = receipt["source"]
    repository = source["repository"]
    artifact_id = int(source["artifact_id"])
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        raise RuntimeError("GITHUB_TOKEN is required to retrieve the immutable prior artifact")
    request = urllib.request.Request(
        f"https://api.github.com/repos/{repository}/actions/artifacts/{artifact_id}/zip",
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {token}",
            "X-GitHub-Api-Version": "2022-11-28",
        },
    )
    opener = urllib.request.build_opener(_StripAuthorizationRedirectHandler())
    with opener.open(request, timeout=90) as response:
        return response.read()


def load_validated_prior_report(root: Path, receipt_path: str) -> tuple[dict[str, Any], dict[str, Any]]:
    receipt = json.loads((root / receipt_path).read_text(encoding="utf-8"))
    archive = download_artifact(receipt)
    actual_archive_sha = _sha256(archive)
    expected_archive_sha = receipt["source"]["archive_sha256"]
    if actual_archive_sha != expected_archive_sha:
        raise ValueError(
            "prior artifact archive SHA-256 mismatch: "
            f"expected {expected_archive_sha}, found {actual_archive_sha}"
        )
    report = parse_report_archive(archive, receipt["source"]["report_file"])
    expected = expected_fingerprints(report, receipt)
    differences = validate_live_fingerprints(root, expected)
    if differences:
        raise PriorReceiptFingerprintMismatch(differences)
    return report, {
        "receipt_path": receipt_path,
        "run_id": receipt["source"]["run_id"],
        "artifact_id": receipt["source"]["artifact_id"],
        "archive_sha256": actual_archive_sha,
        "fingerprinted_paths": len(expected),
        "validated_fingerprints": sum(len(values) for values in expected.values()),
    }


class PriorReceiptFingerprintMismatch(ValueError):
    def __init__(self, differences: list[str]) -> None:
        self.differences = differences
        super().__init__("; ".join(differences))
