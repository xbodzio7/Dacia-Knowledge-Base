# Change-impact matrix — Striker MY26 page-6 drive_type

| Area | Added | Changed | Removed | Result |
|---|---:|---:|---:|---|
| Proposed scalar rows | 11 | 0 | 0 | Page-6 `drive_type` only |
| Master data | 0 | 0 | 0 | Plan-only; no writes |
| Canonical attributes / enum domains | 0 | 0 | 0 | Reuses active `drive_type`, `4x2`, `4x4` |
| Configurations / source links | 0 | 0 | 0 | 11 existing active configurations and links |
| Import operations | 1 | 0 | 0 | One same-table operation, sequentially isolated |

## Evidence

- Source SHA-256: `d9e1e874ceaf2b65faf37650ad7be4b9a7c9710ee1d09cbdee5856c286e62d35`.
- Page-6 text SHA-256: `50993f2e10e3b6d7306d3f2afeaca13b1eb5fb27a16667ce05349ec6e42d3be9`.
- Existing page-6 render SHA-256: `3e9510cd0e1c8322fd1340f40948ded7bfa38f25ad45dd08b86c75d62d0397ca`.
- Origin artifact #14963738199 and canonical source-text provenance receipt are retained and hash-bound.
- Exact source label: `Rodzaj napędu`; source values: 8 × `4X2`, 3 × `4X4`.

## Impact and boundaries

- No inference from `4x2` to `fwd`; use the neutral controlled enum.
- No duplicate Striker `drive_type` natural keys exist in the current master.
- No other attributes, configurations, source records, prices, equipment, availability or ranges are changed.
- No PDF extraction, page rendering, candidate generation or Ollama rerun.
- `fuel_type` is deliberately excluded and must remain a separate operation after this package is applied and verified.
- Protected master-data apply remains unauthorized until the owner approves the exact manifest SHA-256.
