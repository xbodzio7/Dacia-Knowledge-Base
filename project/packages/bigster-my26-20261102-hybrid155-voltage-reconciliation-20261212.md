# Bigster MY26 2026-11-02 — Hybrid 155 system-voltage reconciliation

## Goal
Materialize the direct 2026-11-02 official cennik page-6 Hybrid 155 system-voltage cell for the three exact 4x2 Hybrid 155 configurations. Do not repeat the already completed price, equipment or prior brochure extraction work.

## Evidence
- Archived official PDF: `PDF/Cenniki/DACIA BIGSTER cennik MY26 20261102.pdf`
- Source: `src_pl_bigster_price_my26_20261102`
- SHA-256: `592f28852118b57fe6bdef75864ea479d9e01bb9af9a166108014eff4ae85b5b`
- Printed page 6, technical table, row `Elektryfikacja`, Hybrid 155 column: `280V full hybrid`.
- The rendered page-6 table was checked visually; the voltage cell is aligned under Hybrid 155, not under either mild-hybrid or tribrid column.

## Change-impact matrix

| Surface | Change | Boundary |
|---|---|---|
| `configuration_attribute_values.csv` | +3 `hybrid_system_voltage=280` observations, dated 2026-11-02 | Expression, Extreme and Journey Hybrid 155 4x2 only |
| `source_configurations.csv` | +3 source relationships | Exact same three configurations |
| `sources.csv` | Clarifies the partial page-6 reconciliation | No source identity, date or hash changed |
| Import spec and focused tests | Added | Exact page, source hash, slot, value and IDs |
| Reporting registry and report | Added | Source-bound report with historical conflict boundary |
| Prices, availability, ranges and package mappings | No change | Explicitly out of scope |

## Historical observations
- Preserve the 2026-07-03 price-list observation of 200 V.
- Preserve the 2025-12-10 brochure observation of 280 V.
- Add the 2026-11-02 price-list observation of 280 V. This is a later source observation, not an overwrite or a claim that every earlier source conflict is resolved.
- The separate 2026-10-01 cennik's page-6/page-2 voltage discrepancy remains deferred.

## Acceptance
- Three new master observations, no duplicates.
- Three exact source-to-configuration relationships.
- Historical values unchanged.
- Focused regression and all six protected checks pass on the final exact PR head.
- Do not change main branch protection.
