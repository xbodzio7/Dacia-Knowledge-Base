# Change-impact matrix — AE current cennik master contract audit

- Branch: `ae/current-cennik-master-contract-audit-20261215`
- Base SHA: `5ec7fc9ff5d8f3635c834c23e2f34019b7b6cfd6`
- Package: `latest_official_cennik_current_state_reconciliation_20261215_001`
- Scope: add a fixed, read-only six-model import-contract audit to the existing queued-package preflight.

## Changes
- Add `tools/official_cennik_current_master_contract_audit.py`.
- Route the AE cennik preflight registry through source preflight plus six model checks.
- Extend AE contract tests to pin exact command bindings and prohibit apply-mode commands.
- Document the boundary and remaining work in `project/AE_CURRENT_CENNIK_MASTER_CONTRACT_AUDIT.md`.

## Impact
| Area | Result | Notes |
|---|---|---|
| Master data | N/A | No data files changed. |
| Source registry / temporal manifest | N/A | No source metadata changed. |
| Import specifications | Read-only | Existing model-specific check commands only. |
| PDF artifacts | Read-only | No re-extraction, OCR or rendering. |
| Package lifecycle / state | N/A | Package remains planned; no activation. |
| AE permissions | N/A | No permissions or workflow trigger changes. |
| Branch protection | N/A | Unchanged. |
| Safety | PASS by contract | Exact allowlist; no shell; no user-controlled command arguments; source preflight gates all model checks. |

## Validation
- AE contract tests cover the six exact command bindings and prohibit `--apply`.
- All six required GitHub checks must pass on the final PR head before merge.
- This audit is not the full printed-cell reconciliation and cannot close the package by itself.
