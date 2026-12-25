# Change-impact matrix — Striker MY26 page-6 fuel_type

| Area | Added | Changed | Removed | Result |
|---|---:|---:|---:|---|
| Proposed scalar rows | 5 | 0 | 0 | Page-6 `fuel_type` only |
| Master data | 0 | 0 | 0 | Plan-only; no writes |
| Canonical attributes / enum domains | 0 | 0 | 0 | Reuses active `fuel_type` and `lpg_petrol` |
| Configurations / source links | 0 | 0 | 0 | Five existing active configurations and links |
| Import operations | 1 | 0 | 0 | One sequential same-table operation |

## Evidence

- Source SHA-256: `d9e1e874ceaf2b65faf37650ad7be4b9a7c9710ee1d09cbdee5856c286e62d35`.
- Page-6 text SHA-256: `50993f2e10e3b6d7306d3f2afeaca13b1eb5fb27a16667ce05349ec6e42d3be9`.
- Existing page-6 render SHA-256: `3e9510cd0e1c8322fd1340f40948ded7bfa38f25ad45dd08b86c75d62d0397ca`.
- Origin artifact #14963738199 SHA-256: `058dd3f3708ab4f887d4f0d0997837dae3952fbc6e093db147482fb448b09a5c`.
- Canonical provenance receipt SHA-256: `da4a63f7c6a7d309bb78fc828825df508c3132d401bc065e9434a473d639cdc6`.
- Exact source label/value: `Rodzaj paliwa` / `Benzyna + LPG`.

## Impact and boundaries

- Exact mapping to the already active enum `lpg_petrol`; no new attribute or enum.
- Five active configurations and source links are reused; no duplicate natural keys exist.
- Six Hybrid 150/155 fuel descriptions remain excluded: `Benzyna + elektryczny` has no approved exact canonical mapping.
- No PDF extraction, page rendering, candidate generation or Ollama rerun.
- No changes to prices, equipment, availability, ranges, source registry or configuration inventory.
- Protected master-data apply remains unauthorized until owner approval of the exact staged manifest SHA-256.
