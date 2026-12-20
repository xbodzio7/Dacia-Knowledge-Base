#!/usr/bin/env python3
"""Execute trusted AE import adapters in plan-only or explicitly approved staged mode."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from dkb_ae_import_manifest import validate_manifest


class ExecutionError(RuntimeError):
    """Raised when a trusted import operation cannot be executed safely."""


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _trusted_command(root: Path, operation: dict[str, Any], mode: str) -> list[str]:
    adapters = {
        "configuration_values": (
            "tools/import_configuration_values.py",
            "data/master/configuration_attribute_values.csv",
        ),
        "configuration_value_ranges": (
            "tools/import_configuration_value_ranges.py",
            "data/master/configuration_attribute_value_ranges.csv",
        ),
        "configuration_prices": (
            "tools/import_configuration_prices.py",
            "data/master/configuration_prices.csv",
        ),
        "configuration_attribute_availability": (
            "tools/import_configuration_attribute_availability.py",
            "data/master/configuration_attribute_availability.csv",
        ),
    }
    adapter = adapters.get(operation["importer_type"])
    if adapter is None:
        raise ExecutionError(f"no trusted execution adapter for {operation['importer_type']!r}")
    importer_path, _ = adapter
    command = [
        sys.executable,
        str(root / importer_path),
        "--spec", str((root / operation["spec_path"]).resolve()),
        "--repository", str(root),
    ]
    if mode in {"apply", "verify"}:
        command.append(f"--{mode}")
    return command


def _run_operation(root: Path, operation: dict[str, Any], mode: str) -> dict[str, Any]:
    command = _trusted_command(root, operation, mode)
    completed = subprocess.run(
        command,
        cwd=root,
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    result = {
        "operation_id": operation["id"],
        "importer_type": operation["importer_type"],
        "mode": mode,
        "command": [
            "python",
            {
                "configuration_values": "tools/import_configuration_values.py",
                "configuration_value_ranges": "tools/import_configuration_value_ranges.py",
                "configuration_prices": "tools/import_configuration_prices.py",
                "configuration_attribute_availability": "tools/import_configuration_attribute_availability.py",
            }[operation["importer_type"]],
            "--spec", operation["spec_path"], "--repository", ".",
            *([f"--{mode}"] if mode in {"apply", "verify"} else []),
        ],
        "exit_code": completed.returncode,
        "stdout": completed.stdout,
        "stderr": completed.stderr,
    }
    if completed.returncode != 0:
        raise ExecutionError(
            f"operation {operation['id']} {mode} failed with exit code "
            f"{completed.returncode}: {completed.stderr.strip() or completed.stdout.strip()}"
        )
    return result


def execute_plan(root: Path, manifest_path: Path) -> dict[str, Any]:
    """Run each allowlisted importer without apply and prove master data stayed unchanged."""
    root = root.resolve()
    manifest_path = manifest_path.resolve()
    validated = validate_manifest(root, manifest_path)
    master_paths = {
        "configuration_values": root / "data/master/configuration_attribute_values.csv",
        "configuration_value_ranges": root / "data/master/configuration_attribute_value_ranges.csv",
        "configuration_prices": root / "data/master/configuration_prices.csv",
        "configuration_attribute_availability": root / "data/master/configuration_attribute_availability.csv",
    }
    touched_paths = sorted({master_paths[op["importer_type"]] for op in validated["operations"]})
    for master in touched_paths:
        if not master.is_file():
            raise ExecutionError(f"trusted importer master CSV is missing: {master.relative_to(root)}")
    master_before = {str(path.relative_to(root)): sha256(path) for path in touched_paths}
    operations = [_run_operation(root, operation, "plan") for operation in validated["operations"]]
    master_after = {str(path.relative_to(root)): sha256(path) for path in touched_paths}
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
            "tables": {
                path: {
                    "sha256_before": master_before[path],
                    "sha256_after": master_after[path],
                    "unchanged": master_before[path] == master_after[path],
                }
                for path in master_before
            },
            "unchanged": master_before == master_after,
            "sha256_before": next(iter(master_before.values())),
            "sha256_after": next(iter(master_after.values())),
        },
        "operations": operations,
    }



def _require_approved_staging(root: Path, package_id: str, manifest_digest: str) -> None:
    """Reject apply outside the staging directory created by the trusted main workflow."""
    if os.environ.get("GITHUB_ACTIONS") != "true":
        raise ExecutionError("approved apply is restricted to GitHub Actions staging")
    if os.environ.get("GITHUB_REF") != "refs/heads/main":
        raise ExecutionError("approved apply must be dispatched from trusted main")
    configured_root = os.environ.get("DKB_AE_APPROVED_STAGING_ROOT", "")
    if not configured_root or Path(configured_root).resolve() != root.resolve():
        raise ExecutionError("approved staging root does not match the trusted workflow handoff")
    marker_path = root / ".dkb-ae-staging.json"
    try:
        marker = json.loads(marker_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ExecutionError("trusted staging marker is missing or invalid") from exc
    expected = {
        "schema_version": 1,
        "purpose": "dkb_ae_approved_import_staging",
        "package_id": package_id,
        "manifest_sha256": manifest_digest,
        "created_by_workflow": "dkb-ae-approved-import",
    }
    if marker != expected:
        raise ExecutionError("trusted staging marker identity does not match this package and manifest")


def execute_approved_apply(
    root: Path,
    manifest_path: Path,
    *,
    approval: str,
    expected_manifest_sha256: str,
) -> dict[str, Any]:
    """Apply only after an exact package/hash-bound explicit confirmation.

    This function is intended exclusively for disposable staging worktrees. A
    caller must discard the worktree on any failure and publish changes through
    the separately protected package publisher; this function never pushes.
    """
    root = root.resolve()
    manifest_path = manifest_path.resolve(strict=True)
    actual_manifest_sha256 = sha256(manifest_path)
    if actual_manifest_sha256 != expected_manifest_sha256:
        raise ExecutionError("manifest SHA-256 differs from the explicitly approved digest")

    validated = validate_manifest(root, manifest_path)
    expected_approval = f"APPLY:{validated['package_id']}:{actual_manifest_sha256}"
    if approval != expected_approval:
        raise ExecutionError(
            "explicit approval must exactly match APPLY:<package_id>:<manifest_sha256>"
        )
    _require_approved_staging(root, validated["package_id"], actual_manifest_sha256)

    master_paths = {
        "configuration_values": root / "data/master/configuration_attribute_values.csv",
        "configuration_value_ranges": root / "data/master/configuration_attribute_value_ranges.csv",
        "configuration_prices": root / "data/master/configuration_prices.csv",
        "configuration_attribute_availability": root / "data/master/configuration_attribute_availability.csv",
    }
    touched_paths = sorted({master_paths[op["importer_type"]] for op in validated["operations"]})
    for master in touched_paths:
        if not master.is_file():
            raise ExecutionError(f"trusted importer master CSV is missing: {master.relative_to(root)}")
    master_before = {str(path.relative_to(root)): sha256(path) for path in touched_paths}
    applied: list[dict[str, Any]] = []
    verified: list[dict[str, Any]] = []

    for operation in validated["operations"]:
        applied.append(_run_operation(root, operation, "apply"))
    for operation in validated["operations"]:
        verified.append(_run_operation(root, operation, "verify"))

    master_after = {str(path.relative_to(root)): sha256(path) for path in touched_paths}
    return {
        "schema_version": 1,
        "status": "trusted_import_apply_and_verify_passed",
        "package_id": validated["package_id"],
        "manifest_path": validated["manifest_path"],
        "manifest_sha256": actual_manifest_sha256,
        "operation_count": len(applied),
        "mode": "approved_staged_apply",
        "approval": {
            "confirmation": "package_and_manifest_hash_bound",
            "value": expected_approval,
            "recorded_at_utc": datetime.now(timezone.utc).isoformat(),
        },
        "writes_performed": master_after != master_before,
        "master_data": {
            "tables": {
                path: {
                    "sha256_before": master_before[path],
                    "sha256_after": master_after[path],
                    "changed": master_after[path] != master_before[path],
                }
                for path in master_before
            },
            "changed": master_after != master_before,
            "sha256_before": next(iter(master_before.values())),
            "sha256_after": next(iter(master_after.values())),
        },
        "apply_operations": applied,
        "verify_operations": verified,
        "publication_performed": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--receipt", type=Path, required=True)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--apply-approved", action="store_true")
    mode.add_argument("--plan-only", action="store_true")
    parser.add_argument("--approval", default="")
    parser.add_argument("--expected-manifest-sha256", default="")
    args = parser.parse_args()
    root = args.root.resolve()
    manifest = args.manifest if args.manifest.is_absolute() else root / args.manifest
    receipt = args.receipt.expanduser().resolve()
    try:
        if args.apply_approved:
            if not args.approval or not args.expected_manifest_sha256:
                raise ExecutionError(
                    "--apply-approved requires --approval and --expected-manifest-sha256"
                )
            result = execute_approved_apply(
                root,
                manifest,
                approval=args.approval,
                expected_manifest_sha256=args.expected_manifest_sha256,
            )
        else:
            if args.approval or args.expected_manifest_sha256:
                raise ExecutionError("approval arguments are valid only with --apply-approved")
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
        "writes_performed": result["writes_performed"],
        "receipt": str(receipt),
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
