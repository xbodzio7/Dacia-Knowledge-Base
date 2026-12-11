# Change-impact matrix — Duster Mini speaker-count import

## Package identity

- Package: `duster_mini_speaker_count_import_20261211_001`
- PR: #1043
- Base SHA: `e648316e6e06551dcbbea8095988df3515388b0e`
- Candidate head SHA: pending canonical Baseline Repair write-back; re-fetch before CI sign-off
- Change owner: DKB autonomous maintainer
- Source/evidence: `src_pl_duster_mini_brochure_20251020`; SHA-256 `84040b64bd67391cce4a99ada3021b0ad1a493f9430a666783e4632dd6ce85e8`; PDF pages 15 and 17

## Change inventory

| Entity type | Exact IDs / paths | Added | Changed | Removed | Evidence / reason |
|---|---|---:|---:|---:|---|
| Master scalar observations | `speaker_count`, IDs 9039–9042 | 4 | 0 | 0 | Four exact Media Display base-system observations; value 4 on the source-stated trim pages |
| Canonical attributes | `speaker_count` | 0 | 0 | 0 | Existing active integer attribute reused |
| Import specifications | two Duster Mini page-15/page-17 JSON specs | 2 | 0 | 0 | Separate specs preserve distinct printed page evidence and disjoint ID ranges |
| Completeness scopes | two new Duster Mini speaker-count source scopes | 2 | 0 | 0 | Explicit two-configuration subsets; four expected slots, all four present |
| Source/configuration links | existing source-to-configuration pairs | 0 | 0 | 0 | Four exact links reused; no relationship rows duplicated |
| Reports and registry | speaker-count JSON/Markdown pair and registry entry | 3 | 1 | 0 | Import receipt and explicit downstream missing-data report deferral |
| Tests | shared configuration-value import-spec contract | 1 | 1 | 0 | One regression test verifies exact four rows, page split, source links, and both completeness scopes |
| Project documentation | package note, impact matrix, state and continuity | 2 | 4 | 0 | State promotion is PR-bound; generated baseline files are updated only by the canonical Baseline Repair workflow |

## Change-impact matrix

| Area | Required evidence | Result (PASS / FAIL / N/A) | Evidence | Notes / unresolved items |
|---|---|---|---|---|
| Canonical registries | Exact source, attribute, configuration and source/configuration references | PASS | `sources.csv`, `attributes.csv`, `configurations.csv`, `source_configurations.csv` | Source is active, SHA-256 is registered, attribute is active integer, and all four source/configuration pairs already exist. |
| Configuration inventory | Active/inactive classification and exact applicability | PASS | Two page-specific import specs | Exactly four active Expression/Extreme configurations; no new configuration identity and no cross-powertrain projection. |
| Portfolio summaries | Derived counts reconcile with emitted records | PASS | `configuration_attribute_values.csv`, import specs | Four observations, IDs 9039–9042; values are all 4; no duplicate semantic keys or overwritten rows. |
| Comparison scopes | Supported inclusion and reconciled pair/scope totals | PASS | Two new source-specific completeness scope files | Each scope has two expected speaker-count slots, two present and zero missing. Existing broad Duster scopes remain unchanged; Journey Mild Hybrid 130 is not silently assigned a value. |
| Reports | Direct/transitive consumers reviewed; findings re-evaluated | PASS | `report_registry.json`, import report pair | New import receipt is registered. `existing_configuration_missing_data_analysis` remains `needs_review` because its committed snapshot predates the new values/scopes; the next package must regenerate the portfolio backlog. |
| Exports and release assets | Model/version/configuration coverage and deterministic outputs | N/A | No export or release files changed | No release asset, SQLite schema, or public data-product version is changed by this package. |
| Historical tests | Package-owned fixtures unchanged and passing | PASS | `tests/test_configuration_value_import_specs.py` | One focused regression test checks exact pages, four configurations, integer values, existing importer idempotency, and completeness-scope coverage. |
| Tooling | Isolated import and completeness contracts | PASS | Two declarative import specs and completeness collector | Generic importer verifies registered source files and source/configuration pairs; completeness collector verifies 4/4 source-scoped slots. |
| Generated documentation | Canonical generators and baseline checks pass | N/A | `.github/workflows/baseline-repair.yml` | Generated baseline files are deliberately not hand-edited. The approved Baseline Repair workflow must run against the created PR, update canonical counts and dispatch the required checks. |
| CI | Required checks pass on exact final head SHA | N/A | PR # pending | Merge remains blocked until all six required checks pass on the final head and the branch is zero commits behind main. |

## Test-contract review

- [x] Mutable portfolio-wide counts are derived from canonical registries, not copied into tests as unexplained literals.
- [x] New import rows are asserted exactly once, with exact configuration/source/page scope.
- [x] Optional six-speaker Media Nav Live is not imported as a base-configuration value.
- [x] Existing Journey observations are preserved; no values are projected between powertrains.
- [x] Completeness scopes are source-specific and limited to the four imported configurations.
- [x] Historical missing-data report remains explicitly `needs_review` until a later refresh.
- [x] Generated documentation is reserved for the canonical Baseline Repair workflow.

## Failure classification

| Failure | Category (product / stale report / brittle test / fixture leak / environment / external service) | Evidence inspected | Corrective action | Re-run result |
|---|---|---|---|---|
| Portfolio missing-data snapshot predates the new Duster scopes and values | stale report | `existing_configuration_missing_data_analysis.metadata.json` and PR #1042 diagnostic artifact | Preserve `needs_review`; select a dedicated backlog-refresh package rather than relabel the old snapshot current | Deferred explicitly; no stale totals are reused |

## Closure

- Final tested head SHA: pending.
- Required checks: Python 3.10; Python 3.13; Python 3.14; Package workflow / Windows; Generated documentation / documentation-baseline --check; Repository state / project-state --check.
- Unresolved: the separate Journey Mild Hybrid 130 4×4 speaker count remains outside this batch; portfolio missing-data report refresh is the next package.
- Merge decision: do not merge until the canonical Baseline Repair workflow has updated generated files and all six required checks pass on the exact final head.
