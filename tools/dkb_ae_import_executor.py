#!/usr/bin/env python3
"""Execute trusted AE import adapters in read-only plan mode and emit a receipt."""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from dkb_ae_import_manifest import validate_manifest


class ExecutionError(RuntimeError):
    """Raised when a trusted import operation cannot be planned safely."""


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def execute_plan(root: Path, manifest_path: Path) -> dict[str, Any]:
    """Run each allowlisted importer without apply and prove master data stayed unchanged."""
    root = root.resolve()
    manifest_path = manifest_path.resolve()
    validated = validate_manifest(root, manifest_path)
    master = root / "data/master/configuration_attribute_values.csv"
    if not master.is_file():
        raise ExecutionError("configuration values master CSV is missing")
    master_before = sha256(master)
    operations: list[dict[str, Any]] = []

    for operation in validated["operations"]:
        if operation["importer_type"] != "configuration_values":
            raise ExecutionError(f"no trusted execution adapter for {operation['importer_type']!r}")
        spec = (root / operation["spec_path"]).resolve()
        command = [
            sys.executable,
            str(root / "tools/import_configuration_values.py"),
            "--spec", str(spec),
            "--repository", str(root),
        ]
        completed = subprocess.run(
            command,
            cwd=root,
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        operations.append({
            "operation_id": operation["id"],
            "importer_type": operation["importer_type"],
            "command": ["python", "tools/import_configuration_values.py", "--spec", operation["spec_path"], "--repository", "."],
            "exit_code": completed.returncode,
            "stdout": completed.stdout,
            "stderr": completed.stderr,
        })
        if completed.returncode != 0:
            raise ExecutionError(
                f"operation {operation['id']} plan failed with exit code {completed.returncode}: "
                f"{completed.stderr.strip() or completed.stdout.strip()}"
            )

    master_after = sha256(master)
    if master_after != master_before:
        raise ExecutionError("master data changed during read-only plan execution")
    return {
        "schema_version": 1,
        "status": "trusted_import_plan_passed",
        "package_id": validated["package_id"],
        "manifest_path": validated["manifest_path"],
        "operation_count": len(operations),
        "mode": "plan_only",
        "writes_performed": False,
        "master_data": {
            "path": "data/master/configuration_attribute_values.csv",
            "sha256_before": master_before,
            "sha256_after": master_after,
            "unchanged": True,
        },
        "operations": operations,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--receipt", type=Path, required=True)
    args = parser.parse_args()
    root = args.root.resolve()
    manifest = args.manifest if args.manifest.is_absolute() else root / args.manifest
    receipt = args.receipt.expanduser().resolve()
    try:
        result = execute_plan(root, manifest)
        receipt.parent.mkdir(parents=True, exist_ok=True)
        receipt.write_text(
            json.dumps(result, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
    except (OSError, ValueError, ExecutionError, subprocess.SubprocessError) as exc:
        print(json.dumps({"status": "execution_failed", "error": str(exc)}, ensure_ascii=False, indent=2))
        return 2
    print(json.dumps({
        "status": result["status"],
        "package_id": result["package_id"],
        "operation_count": result["operation_count"],
        "writes_performed": False,
        "receipt": str(receipt),
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
