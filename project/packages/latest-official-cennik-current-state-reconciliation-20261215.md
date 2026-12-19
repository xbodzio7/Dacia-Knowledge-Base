# Latest Official Polish Cennik Current-State Reconciliation

**Package ID:** `latest_official_cennik_current_state_reconciliation_20261215_001`  
**Status:** in progress  
**Priority:** owner-directed highest priority; current cenniks before historical PDFs and brochure backlog  
**As of:** 2026-12-19

## Purpose

Re-establish one unambiguous current-data baseline for the six Dacia model families represented in the current Polish MY26 cennik set. The latest source for each model is the primary reference for present product state. Older cenniks remain available for historical price/change analysis, but their incomplete metadata must not block work on a newer verified edition.

The machine-readable temporal selection is `data/source_intake/official_cennik_source_priority_20261215.json`. Its `current_sources` and `historical_sources` arrays are the temporal-role authority for this snapshot.

## Current source set

| Model | Current source date | Source code | Archive SHA-256 |
|---|---|---|---|
| Sandero / Sandero Stepway | 2026-11-02 | `src_pl_sandero_stepway_price_my26_20261102` | `8ee10aaf69a7807655d3fd9251fc999b7192a2b239ae865ea0e7f9e58dbbf28c` |
| Duster | 2026-11-02 | `src_pl_duster_price_my26_20261102` | `dd6c65d048d7531251967ba39bb8ab6767256882325254e9b3eaafac11d89118` |
| Jogger | 2026-12-08 | `src_pl_jogger_price_my26_20261208` | `80ec9c34596011521d115ce32345615fdd19902fb3b0541c88e7f7fef48824da` |
| Bigster | 2026-11-02 | `src_pl_bigster_price_my26_20261102` | `592f28852118b57fe6bdef75864ea479d9e01bb9af9a166108014eff4ae85b5b` |
| Spring | 2026-02-06 | `src_pl_spring_price_my26_20260206` | `ab36fba1106ca4929c42330df7896cea8fe56e8774353f6cbb5a7a94cfc18055` |
| Striker | 2026-11-02 | `src_pl_striker_price_my26_20261102` | `d9e1e874ceaf2b65faf37650ad7be4b9a7c9710ee1d09cbdee5856c286e62d35` |

All six current source files are already in the repository. Jogger's 2026-12-08 nine-page PDF is archived and hash-verified. Its pages 2–8 are text-identical to the 2026-11-02 edition and are reused; only pages 1 and 9 are treated as the new edition's changed scope. No upload is required.

## Historical source treatment

The 21 earlier cennik records listed in the priority manifest are explicitly temporal-role `historical`. They remain in the source registry and master history. In particular:

- Duster 2026-10-01 has no SHA-256 and only a mutable CDN locator. It is historical and non-blocking; the 2026-11-02 Duster cennik is archived and hash-verified.
- Jogger 2026-11-02 is now historical for price/commercial edition selection. The 2026-12-08 cennik is current; the November edition remains the verified evidence source for text-identical pages 2–8 and the technical table where reused. The 2026-10-01 edition remains earlier technical/commercial history.
- Bigster 2026-10-01 remains the technical-data reference because the November cennik explicitly dates its technical table to 2026-10-01.
- Spring MY25 stock cenniks remain separate historical stock offers and must not be generalized to MY26.

The `sources.csv.status` value `active` is a record-lifecycle status, not a temporal role. Do not change it to `historical`; the allowed enum is enforced by `tools/validators/statuses.py`. Use the temporal-priority manifest instead.

## Existing work to reuse — no repeat extraction

- Sandero/Sandero Stepway: current November prices, technical observations, equipment availability, dimensions and named semantic deferrals are already recorded.
- Duster: all 16 November price cells were reconciled and reused from price history; 64 commercial mappings and 18 exact page-9 dimension observations exist. Keep the 230 V technical-table / 260 V narrative conflict unresolved.
- Jogger: the 2026-12-08 current cennik adds two Expression Eco-G 120 automatic configurations and prices (88,950 PLN five-seat; 93,450 PLN seven-seat). Eleven unchanged November catalogue prices are reused with a 2026-12-08 confirmation date. The new package adds 113 equipment availability observations for the two new configurations, 16 commercial mappings and two seat-count values. Pages 2–8 reuse the November evidence. Four Eco-G 120 automatic elasticity fuel slots remain unresolved; the old Eco-G 100/manual brochure values are not transferable. Metallic-paint applicability remains unresolved.
- Bigster: 13 November catalogue prices and 86 commercial mappings exist. The November technical table is explicitly dated October 1; reuse the 150 scalar and 564 availability observations from that technical edition, plus the separately reconciled 280 V Hybrid 155 observations. Keep HDC and unsupported dimension semantics unresolved.
- Spring: 3 price rows, 10 commercial mappings and 2 ground-clearance observations exist. Reuse brochure/configurator facts; preserve the page-2/page-5 Electric 70 conflict.
- Striker: 11 prices, 121 commercial mappings, 682 equipment availability observations, 423 scalar values and 21 ranges exist. Reuse these; do not repeat pages 3–7 extraction or import.

## Required work

1. Revalidate the six current source identities, archive paths, SHA-256 values and exact page counts against the current branch/main tree, including the 2026-12-08 Jogger source.
2. Refresh the December 10 cennik residual analysis against current main, including the December 12 Bigster voltage import and the latest source notes. Do not copy stale conclusions without rechecking.
3. Reconcile each current source's complete price/configuration matrix against `configuration_prices.csv`, preserving current-source confirmation even where the amount is unchanged and the master row is reused.
4. Reconcile each current source's equipment/options/packages against `configuration_attribute_availability.csv` and `commercial_item_configurations.csv`, including exact grade/configuration applicability.
5. Reconcile technical scalars and ranges against current master data using the source's printed technical-data date, not merely the cover date.
6. Assign each residual fact one canonical disposition: already correct, missing importable, requires update, source conflict, model limitation, out of scope, or needs review.
7. Import only exact, independently verified current-source gaps. Preserve history; do not duplicate unchanged values or overwrite older observations.
8. Correct stale source-register notes and mark earlier editions historical in the temporal-priority manifest. The Jogger 2026-11-02 source is now historical for price/commercial selection but remains reusable for identical pages 2–8.
9. Publish one refreshed source-to-master coverage report with explicit per-model current/historical roles, page coverage, imported/reused counts and named deferrals.

## Acceptance criteria

- Exactly one current source is declared for each of the six model families and MY26/PL scope; Jogger 2026-12-08 is the current edition.
- Every current source path and SHA-256 matches `data/master/sources.csv` and the archived bytes.
- All historical source codes remain available and are explicitly marked historical in the manifest.
- A missing SHA on an older historical source cannot block a newer hash-verified current source.
- All facts from the latest cennik are either represented, imported, or have a named evidence/semantic deferral.
- Current-source confirmation dates are distinguishable from original price-change dates.
- No completed PDF page is re-extracted or re-reviewed without a documented source/content delta.
- Full required CI runs on the final exact PR head.

## Explicit non-goals

- No historical source deletion or rewriting of historical master observations.
- No broad brochure reprocessing while current cennik coverage is being reconciled.
- No configurator-derived replacement of dated cennik values.
- No inferred values from blank cells, P markers, ambiguous qualifiers or unlabelled diagrams.
- No duplicate master rows solely to repeat an unchanged value from a newer edition.

## Verified progress — 2026-12-19

- PR #1149 merged as main commit `2bbaccb7f961bdca53646bc14c54bdedc719b89d` after all six required checks passed on its exact head. The December 8 Jogger cennik is the current edition; the November 2 edition remains historical/reuse evidence for identical pages 2–8.
- The six-family read-only evidence runner passed its retained-source preflight, 51-page evidence coverage and six-model importer-contract audit. Its retained exact catalogue-price comparison matched all 75 facts to current master, including 16 Duster and 11 Jogger unchanged-price confirmations with separate source-confirmation dates. This is a price-only comparison, not a claim that every semantic residual is resolved.
- A targeted review of Striker MY26 cennik page 6 found that three facts previously labelled non-importable had exact canonical mappings:
  - 8 `standing_km` observations for mild hybrid-G 140 manual/automatic and hybrid 150 4x4; Hybrid 155 is explicitly `NC` and remains without a numeric value.
  - 11 `minimum_mass_running_order_without_options` observations, kept distinct from kerb weight.
  - 11 `maximum_cargo_volume_rear_seats_folded` observations, kept distinct from VDA luggage-cover/seat-back measurements.
- Total Striker scalar observations are now 453 (up from 423), across 45 import specifications; 30 new exact master observations were added. The existing 21 ranges are unchanged. The two new canonical attributes are `minimum_mass_running_order_without_options` and `maximum_cargo_volume_rear_seats_folded`.
- No PDF extraction or rendering was repeated. The prior Striker review's three incorrect residual classifications were corrected in the report and regression tests.
- Remaining semantic deferrals are unchanged: Jogger metallic-paint applicability and four Eco-G 120 automatic elasticity slots; Duster Hybrid 155 voltage conflict; Bigster HDC/dimension semantics; Sandero injection/LPG-capacity semantics; Spring power/battery conflict; Striker Hybrid 155 CO2 applicability, tyre fitment and unexplained interior dimensions.

