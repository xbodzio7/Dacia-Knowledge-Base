# Change-impact matrix — Jogger brochure residual reconciliation checkpoint

## Package identity

- Package: `jogger_brochure_residual_reconciliation_20261218_001`
- PR: #1146
- Base SHA: `46ddb0e18c63042f0e24369ea2003b70df8b97d8`
- Candidate head SHA: updated after final matrix/CI commits
- Change owner: DKB autonomous maintainer
- Source: `src_pl_jogger_brochure_20251217`; archived Polish Jogger brochure dated 2025-12-17; SHA-256 `eb4d44436c314d7e38d018af68e7475f03122a27f1e3f30e768f60432d338dd6`
- Scope: exact electric power-steering observation for 22 source-linked Jogger configurations, plus durable reconciliation checkpoint and dependent completeness/reporting contracts.

## Change inventory

| Entity type | Exact IDs / paths | Added | Changed | Removed | Evidence / reason |
|---|---|---:|---:|---:|---|
| Configuration values | `data/master/configuration_attribute_values.csv` | 22 | 0 | 0 | One `steering_type` observation per exact Jogger configuration; IDs 9075–9096; dated 2025-12-17. |
| Import specification | `data/imports/brochure_technical_values/jogger-steering-type-20251217.json` | 1 | 0 | 0 | Source page 14 and grade inheritance pages 15–17; exact 22-configuration applicability. |
| Importer and regression test | `tools/import_jogger_brochure_steering_type_20261218.py`; `tests/test_jogger_brochure_steering_type_20261218.py` | 2 | 0 | 0 | SHA-256/source/configuration/attribute/duplicate/idempotency guards and two focused test cases. |
| Completeness specifications | Four current and four historical Jogger `*_completeness.json` files | 0 | 8 | 0 | Add the newly evidenced canonical technical slot so reporting does not classify valid observations as out-of-spec. |
| Regression tests | Four Jogger reporting-scope tests plus three dated closure/boundary tests | 0 | 7 | 0 | Synchronize Jogger source-coverage section counts and preserve the July 2026 historical review cutoffs. |
| Reports and registry | Jogger reconciliation JSON/Markdown; `data/reporting/report_registry.json` | 2 | 1 | 0 | Durable findings, provenance and direct-input dependency; preserve existing page reviews/imports. |
| Project state and documentation | `project/state.json`, `project/STATE_SUMMARY.md`, README, CHANGELOG, ROADMAP, SESSION_STATE, SESSION_CONTINUITY | 0 | 7 | 0 | Record package progress and refresh baseline counters to 2,118 tests, 24,312 master rows and 9,065 configuration values. |
| Change-impact documentation | This matrix | 1 | 0 | 0 | Required source/master-data impact review for the PR. |

## Change-impact matrix

| Area | Required evidence | Result (PASS / FAIL / N/A) | Evidence (command: ... / artifact: ...) | Notes / unresolved items |
|---|---|---|---|---|
| Canonical registries | Exact source, attribute, configuration and source/configuration references | PASS | artifact: data/master/configuration_attribute_values.csv | Observed: 22 new rows use existing active `steering_type`, 22 active Jogger configurations and existing source-configuration links; no new attribute, configuration or source registry identity was invented. |
| Configuration inventory | Active/inactive classification and source-backed applicability | PASS | artifact: data/imports/brochure_technical_values/jogger-steering-type-20251217.json | Observed: the import specification fixes all 22 active Jogger configurations and page-14 Essential equipment inheritance through Expression, Extreme and Journey on pages 15–17. |
| Portfolio summaries | Derived counts reconcile with emitted records | PASS | artifact: data/reporting/jogger_brochure_residual_reconciliation_20261218_001.json | Observed: exactly 22 scalar observations were added; Jogger configuration-value coverage rises from 2,652/92 attribute groups to 2,674/93; no duplicate 1819 dm³ cargo import was repeated. |
| Comparison scopes | Supported inclusion and reconciled pair/scope totals | PASS | artifact: data/reporting/jogger_ecog120_automatic_completeness.json | Observed: all four current and four historical Jogger completeness scopes include the new slot; the four regression tests update exact denominators and pairwise comparisons. |
| Reports | Direct/transitive consumers reviewed; findings re-evaluated | PASS | artifact: data/reporting/jogger_brochure_residual_reconciliation_20261218_001.md | Observed: JSON/Markdown checkpoint records the resolved steering gap, page dispositions, remaining row-level scope, current cennik boundary and reuse paths; registry direct dependencies match the report's input fingerprints. |
| Exports and release assets | Model/version/configuration coverage and deterministic outputs | N/A | artifact: project/state.json | No public release asset, export schema, SQLite schema or versioned product snapshot is changed by this data-only import. |
| Historical tests | Package-owned fixtures unchanged and passing | PASS | artifact: tests/test_jogger_brochure_steering_type_20261218.py | Observed: two focused tests verify all 22 exact observations, source identity, source links, canonical attribute, idempotency and absence of duplicate rows; four existing reporting-scope tests are synchronized. |
| Tooling | Isolated package/release tests; no real remote access | PASS | artifact: tools/import_jogger_brochure_steering_type_20261218.py | Observed: guarded importer verifies archived PDF SHA-256, source metadata, exact configuration links, active attribute contract, unique IDs/codes and observation identities; dated closure verifiers now exclude later IDs 9075–9096 from their 2026-07 snapshots. `--check` is read-only. |
| Generated documentation | Canonical generators and baseline checks pass | PASS | artifact: project/STATE_SUMMARY.md | Observed: canonical state, generated summary and four managed documentation baseline blocks were synchronized to 2,118 tests, 24,312 rows and 9,065 configuration values. Exact CI check remains authoritative. |
| CI | Required checks pass on exact final head SHA | N/A | artifact: project/SESSION_CONTINUITY.md | Final-head CI is pending after the matrix and report-contract corrections. Do not merge until all six required checks pass on the same head, the branch is current and mergeability is clean. |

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
| First validation rejected the new steering observations as unlisted technical slots in four current and four historical Jogger scopes | stale report / brittle test contract | Python 3.10/3.13/3.14 logs; current and historical Jogger completeness specifications | Add the source-backed `steering_type` slot to all eight specs and synchronize the four exact regression expectations; do not alter or remove historical observations | Reporting jobs passed on the next tested candidate; final exact-head CI pending |
| Report freshness rejected the first checkpoint metadata because its dependency list mixed direct inputs with referenced artifacts and its Markdown Scope parity was not exact | report metadata contract | `tools/report_freshness.py`; Python Quality logs | Restrict `depends_on_paths` to the sole direct fingerprinted input (candidate ledger) and use one exact Scope string in JSON and Markdown; keep other reuse references in report body | Corrected candidate; final exact-head CI pending |
| Change-impact guard required one package matrix for source/master-data and completeness-scope changes | repository policy guard | `tools/change_impact_matrix.py`; Python 3.14 Quality log | Add this complete matrix with all ten required areas and the exact test-contract checklist | Matrix added; final exact-head CI pending |
| Later Jogger steering observations were incorrectly counted inside 2026-07 historical brochure closure tests, and live Jogger source-coverage section denominators increased by one per affected configuration | stale historical scope / brittle test contract | Python 3.10/3.13 logs; July closure verifier filters; four Jogger source-coverage outputs | Exclude IDs 9075–9096 from July-dated closure verifiers/tests, retain the original 277/1,606 historical counts, update the live source-coverage section expectations to 128/192/198/192, and refresh the live master growth assertion from 4,739 to 4,761 | Corrected candidate; final exact-head CI pending |
| Documentation baseline initially lagged the new rows and test cases | generated documentation drift | `tools/documentation_baseline.py`; baseline check output | Refresh state counters and all four managed documentation blocks | Generated documentation check passed on the tested candidate; final exact-head CI pending |

## Closure

- Final tested head SHA: pending exact-head CI.
- Required checks: Python 3.10; Python 3.13; Python 3.14; Package workflow / Windows; Generated documentation / documentation-baseline --check; Repository state / project-state --check.
- No PDF extraction or rendering was repeated; prior Jogger page reviews, candidate ledger, imports and receipts remain the source of continuity.
- Merge only after all six required checks pass on the exact final head, the branch is zero commits behind main and mergeability is clean.
