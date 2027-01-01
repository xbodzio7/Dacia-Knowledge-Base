# Existing Configuration Missing-Data Analysis

- Scope cutoff: 2027-01-01

## Summary

- Active portfolio configurations: 96
- Explicitly excluded configurations: 6
- Active configurations without a completeness scope: 4
- Unique scoped configurations: 86
- Unique missing technical slots: 23
- Unique missing equipment slots: 10
- Active configurations in source-scoped queue: 86
- Completeness scopes: 25
- Configuration entries across completeness scopes: 93
- Missing technical slots: 23
- Missing equipment slots: 12
- Explicitly classified not applicable: 26
- Candidates excluded from selection after an exhausted-source review: 8
- Eligible candidates: 0
- Separately assessed configurations: 10
- Portfolio scope assessments: 2

## Portfolio configurations outside the historical scoped queue

### `sandero_hybrid155_source_scoped`

- Status: `source_scoped_with_deferred_dimension_review`
- Disposition: The exact 2026-08-11 and 2026-11-02 source scopes are reconciled independently for each Hybrid 155 configuration. All declared source-scoped technical and equipment slots must match observations from the same source. The retained 2026-08-11 page-6 model-level dimension diagrams remain a separate deferred mapping decision; their values are not silently transferred to Hybrid 155 configurations or counted as complete in this mapped-slot assessment.
- Scope file: `sandero_hybrid155_automatic_completeness.json`

| Configuration | Technical slots | Exact-source matches | Missing technical | Technical rows | Distinct attributes | Equipment scope | Equipment matches | Missing equipment |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `sandero_iii_expression_hybrid155_automatic` | 30 | 30 | 0 | 30 | 30 | 72 | 72 | 0 |
| `sandero_iii_journey_hybrid155_automatic` | 30 | 30 | 0 | 30 | 30 | 70 | 70 | 0 |
| `sandero_stepway_iii_expression_hybrid155_automatic` | 20 | 20 | 0 | 20 | 20 | 73 | 73 | 0 |
| `sandero_stepway_iii_extreme_hybrid155_automatic` | 20 | 20 | 0 | 20 | 20 | 70 | 70 | 0 |

### `bigster_20261001_automatic_exclusions`

- Status: `separate_review_only`
- Disposition: The 37-slot technical scope (34 distinct attributes, including separate petrol/LPG slots for CO2, combined fuel consumption and fuel-tank capacity) and 94-attribute equipment scope are checked against exact-source observations for all six configurations. All technical and equipment slots are source-matched. Preserve the unresolved HDC applicability decision as a separate review boundary.
- Scope files: `bigster_mildhybridg140_4x2_automatic_completeness.json`, `bigster_tribrid150_4x4_automatic_completeness.json`
- HDC: Do sprawdzenia; retain all six existing configuration-level values without modification. No Boolean operator or powertrain applicability is inferred.

| Configuration | Technical slots | Exact-source matches | Missing technical | Technical rows | Distinct attributes | Equipment scope | Equipment matches | Missing equipment |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `bigster_expression_mildhybridg140_4x2_automatic` | 37 | 37 | 0 | 37 | 34 | 94 | 94 | 0 |
| `bigster_expression_tribrid150_4x4_automatic` | 37 | 37 | 0 | 37 | 34 | 94 | 94 | 0 |
| `bigster_extreme_mildhybridg140_4x2_automatic` | 37 | 37 | 0 | 37 | 34 | 94 | 94 | 0 |
| `bigster_extreme_tribrid150_4x4_automatic` | 37 | 37 | 0 | 37 | 34 | 94 | 94 | 0 |
| `bigster_journey_mildhybridg140_4x2_automatic` | 37 | 37 | 0 | 37 | 34 | 94 | 94 | 0 |
| `bigster_journey_tribrid150_4x4_automatic` | 37 | 37 | 0 | 37 | 34 | 94 | 94 | 0 |

## Ranked source-backed candidates

1. `sandero` / `src_pl_sandero_official_web_configurations_20260723` — technical 6, equipment 8, weighted impact 26 — excluded from selection by `sandero_official_web_source_gap_review.json`.
2. `jogger` / `src_pl_jogger_price_my26_20261208` — technical 5, equipment 0, weighted impact 15 — excluded from selection by `jogger_current_cennik_20261208_source_gap_review.json`.
3. `sandero` / `src_pl_sandero_journey_ecog120_mt_20260626` — technical 4, equipment 0, weighted impact 12 — excluded from selection by `sandero_journey_source_gap_review.json`.
4. `sandero` / `src_pl_sandero_expression_ecog120_mt_20260626` — technical 3, equipment 0, weighted impact 9 — excluded from selection by `sandero_expression_source_gap_review.json`.
5. `sandero` / `src_pl_sandero_stepway_extreme_ecog120_at_20260626` — technical 2, equipment 2, weighted impact 8 — excluded from selection by `sandero_stepway_extreme_auto_source_gap_review.json`.
6. `sandero` / `src_pl_sandero_stepway_expression_ecog120_at_20260626` — technical 1, equipment 2, weighted impact 5 — excluded from selection by `sandero_stepway_expression_auto_source_gap_review.json`.
7. `sandero` / `src_pl_sandero_stepway_expression_ecog120_mt_20260626` — technical 1, equipment 0, weighted impact 3 — excluded from selection by `sandero_stepway_expression_source_gap_review.json`.
8. `sandero` / `src_pl_sandero_stepway_extreme_ecog120_mt_20260626` — technical 1, equipment 0, weighted impact 3 — excluded from selection by `sandero_stepway_extreme_source_gap_review.json`.

## Selection

No eligible source-scoped missing slots remain. Exhausted-source candidates, when present, remain visible for audit only.
