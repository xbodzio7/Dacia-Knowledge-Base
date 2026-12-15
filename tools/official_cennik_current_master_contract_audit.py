#!/usr/bin/env python3
"""Read-only contract audit for the six current Polish MY26 cennik imports."""
from __future__ import annotations
import argparse, json, subprocess, sys
from pathlib import Path
from typing import Any
from official_cennik_current_source_preflight import validate as validate_source_preflight

ROOT = Path(__file__).resolve().parents[1]
# Fixed allowlist. Duster defaults to check(); every other importer uses --check.
AUDIT_COMMANDS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("Duster", ("import_duster_price_list_20261102.py",)),
    ("Jogger", ("import_jogger_price_list_20261102.py", "--check")),
    ("Sandero / Sandero Stepway", ("import_sandero_stepway_price_list_20261102.py", "--check")),
    ("Bigster", ("import_bigster_price_list_commercial_matrix_20261001_20261102.py", "--check")),
    ("Spring", ("import_spring_my26_price_commercial_matrix_20260206.py", "--check")),
    ("Striker", ("import_striker_price_list_commercial_matrix_20261102.py", "--check")),
)

def audit(root: Path = ROOT) -> dict[str, Any]:
    preflight = validate_source_preflight(root)
    checks: list[dict[str, Any]] = []
    if preflight.get("status") != "pass":
        return {"status": "blocked_source_preflight", "source_preflight": preflight,
                "model_checks": checks, "scope_boundary": "read_only_existing_master_import_contracts"}
    for model, command in AUDIT_COMMANDS:
        try:
            completed = subprocess.run(
                [sys.executable, str(root / "tools" / command[0]), *command[1:]],
                cwd=root, check=False, capture_output=True, text=True, timeout=180, shell=False)
            checks.append({"model": model, "command": list(command),
                           "status": "pass" if completed.returncode == 0 else "fail",
                           "exit_code": completed.returncode,
                           "stdout": completed.stdout[-2500:], "stderr": completed.stderr[-2500:]})
        except (OSError, subprocess.TimeoutExpired) as exc:
            checks.append({"model": model, "command": list(command), "status": "error", "error": str(exc)})
    passed = sum(item["status"] == "pass" for item in checks)
    failed = len(checks) - passed
    return {
        "status": "pass" if failed == 0 and len(checks) == len(AUDIT_COMMANDS) else "fail",
        "source_preflight": {"status": preflight["status"],
                             "current_source_count": preflight.get("current_source_count"),
                             "historical_source_count": preflight.get("historical_source_count")},
        "model_check_count": len(checks), "passed_model_checks": passed,
        "failed_model_checks": failed, "model_checks": checks,
        "scope_boundary": [
            "Verifies six existing import specifications against current master rows.",
            "Reuses existing archived PDFs and import specs; no PDF re-extraction or rerender.",
            "Read-only: no master writes, apply/import operations, package activation, PR creation or merge.",
            "Not a complete printed-cell/page-by-page source reconciliation; source conflicts and semantic deferrals remain unresolved."
        ]}

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="emit machine-readable JSON")
    args = parser.parse_args()
    result = audit()
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print("Current cennik master import-contract audit: " + result["status"].upper())
        print(f"Model checks: {result.get('passed_model_checks', 0)}/{result.get('model_check_count', 0)} passed")
        for item in result.get("model_checks", []):
            print(f"{item['model']}: {item['status']}")
            detail = item.get("stdout") or item.get("stderr") or item.get("error")
            if detail: print(detail)
        for boundary in result.get("scope_boundary", []): print("SCOPE: " + boundary)
    return 0 if result["status"] == "pass" else 1

if __name__ == "__main__":
    raise SystemExit(main())
