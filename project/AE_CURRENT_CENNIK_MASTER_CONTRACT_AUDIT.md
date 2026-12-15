# AE current-cennik master contract audit

**Package:** `latest_official_cennik_current_state_reconciliation_20261215_001`  
**Added:** 2026-12-15  
**Mode:** automatic, read-only prerequisite audit while the package remains planned.

## Purpose

After the six-source identity preflight, the autonomous engine runs the six existing model-specific importer contracts in check-only mode against current master data:

- Duster MY26 2026-11-02 (default command is check-only; no `--apply`)
- Jogger MY26 2026-11-02 (`--check`)
- Sandero / Sandero Stepway MY26 2026-11-02 (`--check`)
- Bigster MY26 2026-11-02 (`--check`)
- Spring MY26 2026-02-06 (`--check`)
- Striker MY26 2026-11-02 (`--check`)

The command list is a fixed allowlist in `tools/official_cennik_current_master_contract_audit.py`; it is not read from project state, workflow inputs or PR content.

## What this establishes

- Current source identity, archived-byte SHA-256 and source/configuration links pass the existing source preflight.
- Existing reviewed import specifications still match their model-specific master rows.
- Existing completed work is reused; no importer is run in apply mode.
- Any failed model contract is reported with its model name and captured output.

## What this does not establish

This is not the full current-source page/cell reconciliation required by the package manifest. It does not independently read every printed cennik cell, count PDF pages, resolve semantic conflicts, find facts absent from existing import specifications, or refresh the six-family coverage report. Existing named deferrals remain open until supported by unambiguous source evidence.

## Safety boundary

No PDF extraction, OCR, rendering, browser access, network download, master CSV mutation, import, package activation, state transition, PR creation or merge. No arbitrary command or script path can be supplied. The source preflight is mandatory; model checks are skipped if it fails. The package stays `planned`.

## Next stage

Use the audit result to identify drift in already-imported facts. Then review only current-source cells lacking valid retained evidence, refresh the dated residual report, and import only exact verified gaps through the existing package workflow.
