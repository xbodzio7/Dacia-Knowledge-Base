# Portfolio Missing-Data Scope Expansion and Canonical Backlog

**Package:** `dacia_portfolio_missing_data_scope_expansion_20261211_001`  
**Status:** in progress  
**Verified base:** `main` at `adaf6e0af04b0cacdd93de0ba88f8c15fca69e7a` (2026-12-11)  
**Master-data changes:** none

## Purpose

Convert the existing source-scoped missing-data view into an actionable portfolio backlog without treating absent scope definitions as zero missing data, copying sibling-configuration values, or repeating source reviews already classified as exhausted.

## Portfolio boundary

The canonical configuration inventory contains **105 active configurations**. The earlier diagnostic run `48656574655` was generated against base `71a34e0972fa55fcb36bccc58bd9e17db2026766` and is stale. A fresh report was regenerated on 2026-12-11 by Quality run `48735884531` against branch commit `35c6215122c75099d06375cb5f9b305f70219c73`; its artifact is `16495644439`. The current result confirms 105 active configurations, 95 uniquely scoped, 4 unscoped, 6 separately excluded Bigster configurations, 39 unique missing technical slots and 10 unique missing equipment slots. It remains `needs_review` and authorizes no import by itself.

## Current diagnostic — 2026-12-11

Quality run [`48735884531`](https://github.com/xbodzio7/Dacia-Knowledge-Base/actions/runs/48735884531) completed successfully on the package branch. Its `dkb-source-gap-diagnostics` artifact (`16495644439`) contains the regenerated JSON/Markdown report and metadata.

| Measure | Current result |
|---|---:|
| Active portfolio configurations | 105 |
| Unique configurations with completeness scopes | 95 |
| Unscoped active configurations | 4 |
| Separately excluded Bigster configurations | 6 |
| Completeness scope files | 25 |
| Scoped configuration entries | 102 |
| Unique missing technical slots | 39 |
| Missing technical slots across scope entries | 41 |
| Unique missing equipment slots | 10 |
| Missing equipment slots across scope entries | 12 |
| Explicitly classified not applicable | 0 |
| Source-gap candidate groups | 8 |
| Exhausted source-gap groups | 8 |
| Import-eligible candidates | 0 |

The 39/10 counts are now current as of this regenerated report, not inherited from the stale 2026-12-10 artifact. All eight ranked source groups remain `source_exhausted_not_stated`; the diagnostic therefore identifies **no safe batch import from the currently reviewed sources**.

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
- Do not reopen the historical 1,266-candidate / 52-package PDF residual queue: `verified_pdf_candidate_residual_review_closure.json` records complete assignment of all candidates, and the 2026-11-05 re-entry review records later closures and exact-source checks.
- Reuse the completed official MY26 cennik residual refresh (PR #1035); it concluded `verified_no_op_no_additional_safe_cennik_import`.
- The 39 technical and 10 equipment missing-slot groups are current as of the fresh 2026-12-11 diagnostic, but no associated candidate is import-eligible.
- No new source extraction, master-data import, availability change or not-applicable classification is authorized by this assessment.

## Next execution step

1. Preserve the fresh current report and its 39/10 gap counts as the validated portfolio baseline.
2. Keep the four empty-scope Sandero Hybrid 155 configurations and six excluded Bigster automatic configurations explicit; do not convert their observed row counts into expected-slot counts.
3. Record that all eight existing source-gap groups are exhausted and zero candidates are import-eligible.
4. Reuse the closed PDF residual-queue receipts and the completed cennik refresh; do not repeat those searches.
5. Select the next batch only from a genuinely new official source or a separately justified scope-contract task.
