# Existing Configuration Missing-Data Analysis

- Scope cutoff: 2026-12-23

## Summary

- Active portfolio configurations: 96
- Explicitly excluded configurations: 6
- Active configurations without a completeness scope: 9
- Unique scoped configurations: 92
- Unique missing technical slots: 31
- Unique missing equipment slots: 10
- Active configurations: 92
- Completeness scopes: 26
- Scoped configurations: 99
- Missing technical slots: 31
- Missing equipment slots: 12
- Explicitly classified not applicable: 32
- Candidates excluded from selection after an exhausted-source review: 7
- Eligible candidates: 1
- Separately assessed configurations: 10
- Portfolio scope assessments: 2

## Portfolio configurations outside the historical scoped queue

### `sandero_hybrid155_empty_scope`

- Status: `scope_placeholder_without_expected_slots`
- Disposition: Observed rows are retained as evidence, but missing counts are undefined until exact expected-slot lists are authored from applicable official sources.
- Scope file: `sandero_hybrid155_automatic_completeness.json`

| Configuration | Scalar value rows | Distinct scalar attributes | Equipment availability rows | Value-range rows |
|---|---:|---:|---:|---:|
| `sandero_iii_expression_hybrid155_automatic` | 36 | 36 | 72 | 0 |
| `sandero_iii_journey_hybrid155_automatic` | 36 | 36 | 70 | 0 |
| `sandero_stepway_iii_expression_hybrid155_automatic` | 26 | 26 | 73 | 0 |
| `sandero_stepway_iii_extreme_hybrid155_automatic` | 26 | 26 | 70 | 0 |

### `bigster_20261001_automatic_exclusions`

- Status: `separate_review_only`
- Disposition: The declared equipment scope is checked against exact-source availability. Keep these configurations separate from the historical scoped queue; preserve the unresolved HDC decision.
- Scope files: `bigster_mildhybridg140_4x2_automatic_completeness.json`, `bigster_tribrid150_4x4_automatic_completeness.json`
- HDC: Do sprawdzenia; retain all six existing configuration-level values without modification. No Boolean operator or powertrain applicability is inferred.

| Configuration | Technical rows | Distinct technical attributes | Equipment scope | Exact-source matches | Missing equipment |
|---|---:|---:|---:|---:|---:|
| `bigster_expression_mildhybridg140_4x2_automatic` | 37 | 34 | 94 | 94 | 0 |
| `bigster_expression_tribrid150_4x4_automatic` | 37 | 34 | 94 | 94 | 0 |
| `bigster_extreme_mildhybridg140_4x2_automatic` | 37 | 34 | 94 | 94 | 0 |
| `bigster_extreme_tribrid150_4x4_automatic` | 37 | 34 | 94 | 94 | 0 |
| `bigster_journey_mildhybridg140_4x2_automatic` | 37 | 34 | 94 | 94 | 0 |
| `bigster_journey_tribrid150_4x4_automatic` | 37 | 34 | 94 | 94 | 0 |

## Ranked source-backed candidates

1. `jogger` / `src_pl_jogger_price_my26_20261208` — technical 13, equipment 0, weighted impact 39 — eligible.
2. `sandero` / `src_pl_sandero_official_web_configurations_20260723` — technical 6, equipment 8, weighted impact 26 — excluded from selection by `sandero_official_web_source_gap_review.json`.
3. `sandero` / `src_pl_sandero_journey_ecog120_mt_20260626` — technical 4, equipment 0, weighted impact 12 — excluded from selection by `sandero_journey_source_gap_review.json`.
4. `sandero` / `src_pl_sandero_expression_ecog120_mt_20260626` — technical 3, equipment 0, weighted impact 9 — excluded from selection by `sandero_expression_source_gap_review.json`.
5. `sandero` / `src_pl_sandero_stepway_extreme_ecog120_at_20260626` — technical 2, equipment 2, weighted impact 8 — excluded from selection by `sandero_stepway_extreme_auto_source_gap_review.json`.
6. `sandero` / `src_pl_sandero_stepway_expression_ecog120_at_20260626` — technical 1, equipment 2, weighted impact 5 — excluded from selection by `sandero_stepway_expression_auto_source_gap_review.json`.
7. `sandero` / `src_pl_sandero_stepway_expression_ecog120_mt_20260626` — technical 1, equipment 0, weighted impact 3 — excluded from selection by `sandero_stepway_expression_source_gap_review.json`.

8. `sandero` / `src_pl_sandero_stepway_extreme_ecog120_mt_20260626` — technical 1, equipment 0, weighted impact 3 — excluded from selection by `sandero_stepway_extreme_source_gap_review.json`.

## Selection

Selected `jogger` with source `src_pl_jogger_price_my26_20261208` as the highest-impact eligible follow-up. Candidates documented as `source_exhausted_not_stated` remain visible in the ranking but cannot be selected again. The next sprint must verify exact source rows before importing values and must not infer missing data.
