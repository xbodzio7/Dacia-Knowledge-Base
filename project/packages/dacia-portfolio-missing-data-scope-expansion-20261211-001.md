# Portfolio Missing-Data Scope Expansion and Canonical Backlog

**Package:** `dacia_portfolio_missing_data_scope_expansion_20261211_001`  
**Status:** in progress  
**Verified base:** `main` at `adaf6e0af04b0cacdd93de0ba88f8c15fca69e7a` (2026-12-11)  
**Master-data changes:** none

## Purpose

Convert the existing source-scoped missing-data view into an actionable portfolio backlog without treating absent scope definitions as zero missing data, copying sibling-configuration values, or repeating source reviews already classified as exhausted.

## Portfolio boundary

The canonical configuration inventory contains **105 active configurations**. The previous diagnostic run `48656574655` was generated against base `71a34e0972fa55fcb36bccc58bd9e17db2026766` and is marked `needs_review` in canonical state. Its counts of 95 scoped configurations, 4 unscoped configurations, 6 excluded Bigster configurations, 39 technical slots and 10 equipment slots are historical diagnostic evidence, not a current regenerated portfolio result.

## Assessment A — four Sandero / Sandero Stepway Hybrid 155 configurations

All four configurations are active and represented by `data/reporting/sandero_hybrid155_automatic_completeness.json`, effective 2026-08-11. That scope deliberately contains **zero expected technical slots and zero expected equipment attributes**. It is therefore a placeholder, not a completeness contract.

| Configuration | Scalar value rows | Distinct scalar attributes | Equipment availability rows | Aug-11 rows | Nov-02 rows |
|---|---:|---:|---:|---:|---:|
| `sandero_iii_expression_hybrid155_automatic` | 36 | 36 | 72 | 66 | 6 |
| `sandero_iii_journey_hybrid155_automatic` | 36 | 36 | 70 | 63 | 7 |
| `sandero_stepway_iii_expression_hybrid155_automatic` | 26 | 26 | 73 | 67 | 6 |
| `sandero_stepway_iii_extreme_hybrid155_automatic` | 26 | 26 | 70 | 62 | 8 |

All four have zero value-range rows. Existing scalar observations are linked to the 2026-08-11 and 2026-11-02 Polish price-list sources. The November source adds technical, dimension and grade-level scalar attributes, so the current distinct-attribute counts are 26–36 rather than the older 16-slot audit snapshot. The observed rows are not evidence that every expected attribute is present. **No missing-slot count can be calculated** until the exact source-backed technical and equipment expectation sets are defined for these four configurations.

**Disposition:** `scope_placeholder_without_expected_slots`. Next work is to derive an explicit expected-slot contract from exact applicable official sources and current source relationships. Do not clone the full attribute lists of Eco-G or sibling configurations.

## Assessment B — six explicitly excluded Bigster automatic configurations

The six configurations remain separately assessed rather than silently mixed into the historical 95-configuration source-scoped subset.

| Configuration | Technical value rows | Distinct technical attributes | Equipment attributes expected | Exact-source availability matches |
|---|---:|---:|---:|---:|
| `bigster_expression_mildhybridg140_4x2_automatic` | 25 | 22 | 94 | 94 |
| `bigster_extreme_mildhybridg140_4x2_automatic` | 25 | 22 | 94 | 94 |
| `bigster_journey_mildhybridg140_4x2_automatic` | 25 | 22 | 94 | 94 |
| `bigster_expression_tribrid150_4x4_automatic` | 25 | 22 | 94 | 94 |
| `bigster_extreme_tribrid150_4x4_automatic` | 25 | 22 | 94 | 94 |
| `bigster_journey_tribrid150_4x4_automatic` | 25 | 22 | 94 | 94 |

The 25 technical rows per configuration are linked to `src_pl_bigster_price_my26_20261001`; the 94 equipment availability rows per configuration also match that exact source. The technical reconciliation documents 22 declarative import specifications and 150 dated observations across the six configurations.

**Unresolved boundary:** the 2026-10-01 HDC wording conflicts with the grade-level matrix. The existing review classifies HDC as `Do sprawdzenia`; preserve all six current configuration-level statuses and do not infer an AND/OR rule or modify availability.

The four manual mild-hybrid-G 140 configurations are not part of this six-configuration exclusion set; they remain within the separate manual scope.

**Disposition:** `separate_review_only`; no equipment gap is exposed by the declared 94-attribute scope, while the HDC interpretation remains explicitly unresolved. This does not certify completeness beyond the registered source scope.

## Work reuse and no-repeat boundary

- Reuse the current master rows, the two Bigster completeness scopes, the Sandero Hybrid 155 placeholder scope, the Bigster page-6 technical reconciliation and the HDC ambiguity review.
- Do not repeat the eight source-gap reviews already classified `source_exhausted_not_stated`.
- Do not treat the old 2026-12-10 diagnostic artifact as current after the Stepway closure commit.
- The 39 technical and 10 equipment missing-slot groups remain a prior baseline only until the canonical generator is rerun against the current exact main inputs.
- No new source extraction, master-data import, availability change or not-applicable classification is authorized by this assessment.

## Next execution step

1. Refresh the missing-data analysis against the current main baseline.
2. Extend the portfolio report so the four empty-scope configurations and six excluded Bigster configurations are explicit records with distinct dispositions, not silently omitted or counted as zero gaps.
3. Reconcile all existing scoped missing-slot groups from the fresh output and de-duplicate by exact configuration/attribute/fuel/gear key.
4. Identify only source-backed batch work not already exhausted; otherwise record the precise missing source or scope contract.
5. Update canonical state, generated summary, tests and continuity checkpoint with the final package outcome.
