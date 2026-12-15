# Dacia MY26 Cennik — Post-2026-12-10 Current-Main Delta Review

**Report ID:** `dacia_my26_cennik_post_20261210_delta_review_20261215_001`  
**Reviewed:** 2026-12-15  
**Analysed main:** `88e534efa3d1a49687a2feb0921554865c6c2050`  
**Status:** reviewed with explicit deferrals

## Scope and limitation

This is a focused delta review after the 2026-12-10 six-family residual report. It checks the six manifest-selected current source identities against `data/master/sources.csv` and counts current master rows by source code. It does **not** claim a new full page-by-page cennik reconciliation.

## Current-source identity check

**PASS — six of six sources match** between the temporal-priority manifest and `sources.csv` on source code, document date, repository path and SHA-256 metadata. All six retain the valid lifecycle status `active`.

| Model | Current edition | Source code | SHA-256 metadata |
|---|---|---|---|
| Sandero / Stepway | 2026-11-02 | `src_pl_sandero_stepway_price_my26_20261102` | `8ee10aaf…dbbf28c` |
| Duster | 2026-11-02 | `src_pl_duster_price_my26_20261102` | `dd6c65d0…1d89118` |
| Jogger | 2026-11-02 | `src_pl_jogger_price_my26_20261102` | `94324e97…b65a5da` |
| Bigster | 2026-11-02 | `src_pl_bigster_price_my26_20261102` | `592f2885…e85b5b` |
| Spring | 2026-02-06 | `src_pl_spring_price_my26_20260206` | `ab36fba1…fc18055` |
| Striker | 2026-11-02 | `src_pl_striker_price_my26_20261102` | `d9e1e874…e62d35` |

This verifies manifest-to-registry consistency, not a fresh cryptographic hash of the PDF bytes or a new PDF page count.

## Current master rows by selected source

| Model | Config links | Price cells | Direct price rows | Reused price rows | Commercial mappings | Scalars | Availability | Ranges |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Sandero / Stepway | 19 | 15 | 15 | 0 | 209 | 111 | 27 | 0 |
| Duster | 16 | 16 | 0 | 16 | 64 | 18 | 0 | 0 |
| Jogger | 12 | 11 | 0 | 11 | 12 | 0 | 0 | 0 |
| Bigster | 3 | 13 | 13 | 0 | 86 | 3 | 0 | 0 |
| Spring | 3 | 3 | 3 | 0 | 10 | 2 | 0 | 0 |
| Striker | 11 | 11 | 11 | 0 | 121 | 423 | 682 | 21 |
| **Current-source totals** | **64** | **69** | **42** | **27** | **502** | **557** | **709** | **21** |

The 27 reused price cells are 16 Duster and 11 Jogger values. They are intentionally not duplicated. The current-state evidence also reuses Bigster's 2026-10-01 technical table (150 scalar observations and 564 availability observations) because the November cennik explicitly dates its technical data to October 1. Jogger's October commercial evidence (54 mappings) remains relevant where unchanged. Including those reused records gives 707 scalar observations, 1,273 availability observations and 556 commercial mappings in the broader current-state coverage.

## Confirmed post-report change

The 2026-12-12 Bigster import added **three 280 V Hybrid 155 observations** from page 6 of the 2026-11-02 cennik for the exact Expression, Extreme and Journey 4x2 automatic configurations. It added three source-configuration links, no duplicate rows and overwrote no historical observations. The December 10 report predates this change; its scalar total is therefore stale by three.

Evidence: `data/reporting/bigster_my26_20261102_hybrid155_voltage_import_20261212_001.json`.

## Historical-source handling

Duster 2026-10-01 remains historical and non-blocking despite its missing SHA and mutable CDN locator. The 2026-11-02 Duster source is the current edition and has matching path/SHA metadata in the selector and source registry. No historical source was deleted or rewritten.

## Remaining work

1. Complete cell-by-cell current-source reconciliation for prices, equipment/options/packages, scalars and ranges using existing import reports and retained page evidence.
2. Keep the known Duster 230/260 V conflict, Jogger metallic-paint applicability, Bigster HDC/dimension semantics and Spring power/battery conflict deferred unless new exact evidence resolves them.
3. Represent latest-source price confirmation separately from original price effective/change date where an unchanged row is reused.
4. Refresh the full six-family report only after those checks are completed.

No master-data rows were changed in this delta review. No PDF was re-extracted or rerendered.
