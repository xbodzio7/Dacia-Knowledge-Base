# Change-impact matrix — Stepway automatic gear-shift indicator scope

## Package identity

- Package: `stepway_auto_gear_shift_na_20270102`
- PR: #1370
- Base SHA: `3f19ce5a001c3ce91f73527925e9c474fd89a0fb`
- Candidate head SHA: `881ea3e7237f728090b22cd6519a229b306ac014` (initial package head; later report synchronization commits are part of the same PR)
- Change owner: DKB autonomous maintainer
- Evidence: `data/reporting/sandero_stepway_ecog120_automatic_gap_evidence.json`; exact automatic-configuration declarations in `data/reporting/sandero_stepway_ecog120_automatic_completeness.json`.

## Change inventory

| Entity type | Exact IDs | Added | Changed | Removed | Evidence / reason |
|---|---|---:|---:|---:|---|
| Completeness scopes | The two Stepway automatic configurations are removed from the shared five-manual-configuration scope and covered exclusively by the exact Stepway-automatic scope, where `gear_shift_indicator` is not applicable | 0 | 2 | 0 | Both exact entries are classified `out_of_scope` with `automatic_transmission_scope`; the evidence basis is `transmission_type=automatic`. |
| Gap-evidence decisions | All 21 active gap-evidence decisions for the two Stepway automatic configurations removed from the shared/manual and dedicated-auto missing-slot specs | 0 | 0 | 21 | The 19 shared-scope decisions no longer belong to the five-manual-configuration scope; the two dedicated-auto gear-shift decisions are not applicable. Both original per-source review receipts remain intact. |
| Master data | No master observations or source registrations | 0 | 0 | 0 | No CSV master-data rows, source registry entries, or source/configuration links are changed. |
| Configuration records | No configuration identity or status changes | 0 | 0 | 0 | The two existing active configurations remain unchanged. |
| Derived reports | Gap-resolution plan JSON plus missing-data analysis JSON, Markdown and provenance sidecar | 0 | 4 | 0 | The canonical plan and missing-data generators both consume the corrected scope/evidence; report status remains `needs_review`. |

## Change-impact matrix

| Area | Required evidence | Result (PASS / FAIL / N/A) | Evidence (command: ... / artifact: ...) | Notes / unresolved items |
|---|---|---|---|---|
| Canonical registries | Exact IDs and referential integrity | N/A | artifact: data/reporting/sandero_stepway_ecog120_automatic_completeness.json | N/A: no canonical model, version, configuration, attribute, source or master observation registry is changed. |
| Configuration inventory | Active/inactive classification and source-backed applicability | PASS | artifact: data/reporting/sandero_stepway_ecog120_automatic_gap_evidence.json | Observed: both exact active automatic configurations are represented in the dedicated auto-only scope; their per-source receipts independently record `out_of_scope` with reason `automatic_transmission_scope` and basis `transmission_type=automatic`. The shared scope now contains only the five manual configurations. |
| Portfolio summaries | Derived counts reconcile with emitted records | N/A | artifact: project/state.json | N/A: no master-data or canonical project-state counters are changed by this completeness-scope correction. |
| Comparison scopes | Supported inclusion and reconciled pair/scope totals | PASS | artifact: data/reporting/sandero_stepway_ecog120_automatic_completeness.json | Observed: the two automatic configurations are excluded from the shared manual scope and receive `gear_shift_indicator` not-applicable only in the dedicated auto-only scope; all 19 shared-scope decisions for the two automatic configurations are removed because those configurations are covered exclusively by the dedicated auto scope; the two auto-only gear-shift decisions are excluded as not applicable. Both per-source review receipts remain intact. Manual-transmission scopes remain unchanged. |
| Reports | Direct/transitive consumers reviewed; findings re-evaluated | PASS | command: python tools/configuration_gap_resolution_plan.py --write-plan-spec data/reporting/configuration_gap_resolution_plan.json; command: python tools/existing_configuration_missing_data_analysis.py --reports-only | Observed: the canonical plan generator removes the two out-of-scope gear-shift decisions and renumbers its sequence; the missing-data generator reports 20 technical and 8 equipment gaps, with the two automatic configurations complete in their dedicated scope. The JSON, Markdown, provenance sidecar and gap-plan JSON are synchronized from canonical CI outputs. The report remains `needs_review`. |
| Exports and release assets | Model/version/configuration coverage and deterministic outputs | N/A | artifact: tools/existing_configuration_missing_data_analysis.py | N/A: no export schema, release asset, buyer-page implementation or product version is changed. |
| Historical tests | Package-owned fixtures unchanged and passing | N/A | artifact: tests/test_existing_configuration_missing_data_analysis.py | N/A: no historical source fixture or test expectation is rewritten; exact-head CI remains authoritative for regression results. |
| Tooling | Isolated package/release tests; no real remote access | N/A | artifact: tools/existing_configuration_missing_data_analysis.py | N/A: no tooling implementation or import/write path is changed; only a declared completeness input is corrected. |
| Generated documentation | Canonical generators and baseline checks pass | N/A | artifact: project/STATE_SUMMARY.md | N/A: canonical project state and generated documentation are not modified by this report-scope-only correction. |
| CI | Required checks pass on exact final head SHA | N/A | artifact: .github/workflows/quality.yml | N/A: this matrix does not pre-certify its own PR; all six required checks remain mandatory on the exact final head. |

## Test-contract review

- [x] Mutable portfolio-wide counts are derived from canonical registries, not copied into tests as unexplained literals.
- [x] Exact counts are limited to immutable fixtures or explicitly frozen, versioned contracts.
- [x] Existing package tests remain bounded to their own manifests and source/configuration scopes.
- [x] New package records are asserted exactly once, with explicit negative checks for duplicates/out-of-scope records.
- [x] Aggregate counts are reconciled independently against emitted records.
- [x] Historical snapshots and release baselines were not regenerated from current live data.
- [x] Changed report dependencies are reviewed; stale reports remain needs_review until re-evaluated.
- [x] Package lifecycle tests use fresh temporary repositories/staging areas and a local bare remote if push behavior is tested.
- [x] Negative-path fixtures cannot contaminate success-path tests.
- [x] The final diff was reviewed against the exact base SHA.

## Failure classification

| Failure | Category (product / stale report / brittle test / fixture leak / environment / external service) | Evidence inspected | Corrective action | Re-run result |
|---|---|---|---|---|
| Initial Quality run stopped at the change-impact gate because the completeness-scope change had no accompanying matrix | environment | artifact: tools/change_impact_matrix.py | Add this package-scoped matrix in the same PR; preserve the gate and do not alter source/master data to avoid it. | Pending rerun on the updated PR head. |

## Closure

- Final tested and merged main SHA: pending.
- Required checks: all six required checks must pass on one exact final head SHA.
- Unresolved findings: all other missing values remain unchanged; no current configurator facts are inferred or imported.
- Merge decision: pending exact-head validation; 1.22.0 remains paused.
