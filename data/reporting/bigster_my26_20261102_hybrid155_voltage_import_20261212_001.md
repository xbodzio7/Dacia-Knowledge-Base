# Bigster MY26 2026-11-02 — Hybrid 155 system-voltage import
Report ID: bigster_my26_20261102_hybrid155_voltage_import_20261212_001
Generated: 2026-12-12T00:41:00+01:00
Analysed commit: 29ab6f46d1286fb732b66c5cefdfa4c431b1e09a
Status: needs_review
Scope: Import the official Polish Bigster MY26 2026-11-02 cennik page-6 Hybrid 155 system-voltage cell (280 V) for the exact Expression, Extreme and Journey 4x2 configurations; preserve earlier dated observations.

- Package: `bigster_my26_20261102_hybrid155_voltage_import_20261212_001`
- Source: `src_pl_bigster_price_my26_20261102`
- Effective date: 2026-11-02
- Source PDF SHA-256: `592f28852118b57fe6bdef75864ea479d9e01bb9af9a166108014eff4ae85b5b`
- Evidence: printed page 6, technical table, row **Elektryfikacja**.

## Imported fact

The Hybrid 155 column explicitly states **280V full hybrid**. The value is recorded as `hybrid_system_voltage=280 V` for exactly three source-listed 4x2 configurations:

- `bigster_expression_hybrid155_4x2_automatic`
- `bigster_extreme_hybrid155_4x2_automatic`
- `bigster_journey_hybrid155_4x2_automatic`

Three observations were added with observation date 2026-11-02 (IDs 9051–9053). Three matching source-to-configuration links were added.

## Historical and conflict boundary

The prior 200 V observations from the 2026-07-03 price list and 280 V observations from the 2025-12-10 brochure remain unchanged. The new dated cennik observation is consistent with the earlier brochure evidence, but the historical source conflict is retained rather than silently overwritten.

The separate 2026-10-01 cennik's page-6/page-2 voltage discrepancy is not resolved here. No other technical values, ranges, equipment availability, prices or package mappings are changed.

## Validation

- Exact archived PDF SHA-256 is checked by the focused test.
- Exact three-configuration scope, source date, attribute, value and IDs are checked.
- Historical observations and source links are checked for preservation and bounded applicability.
- Full required CI checks remain the merge gate.


## Impact revalidation deferral

The shared master scalar CSV changed in PR #1049. The twelve appended observations are exclusively Sandero hatchback and do not overlap this Bigster report's configurations, but the repository-wide analytical impact gate requires paired report revalidation. Deferred pending a dedicated impact review; do not treat this report as current.
