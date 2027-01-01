# Change-impact matrix — Jogger Eco-G 120 automatic elasticity write-back alignment

## Package identity

- Package: jogger_expression_ecog120_automatic_elasticity_20261227_001
- Corrective scope: align current source relationships, comparison-gap decisions and regression contracts with the four already-approved and successfully written-back brochure observations.
- Base: PR #1369 head before this correction, ef81098fb37b79be50f217fe66cec84084d20c99.
- Approved source: official Dacia Jogger brochure dated 2025-12-17, printed page 19, SHA-256 eb4d44436c314d7e38d018af68e7475f03122a27f1e3f30e768f60432d338dd6.
- Master-data values: IDs 9371–9374 remain unchanged; this correction changes only source relationship notes and dependent evidence/test contracts.

## Change inventory

| Entity type | Exact IDs / paths | Added | Changed | Removed | Evidence / reason |
|---|---|---:|---:|---:|---|
| Source relationships | data/master/source_configurations.csv rows 489–490 | 0 | 2 | 0 | Correct the prior note that misidentified the page-19 column as Eco-G100/manual. The retained page-19 receipt explicitly identifies Eco-G 120 auto, LPG/Benzyna, IV gear and 5-/7-seat rows. |
| Comparison evidence decisions | data/reporting/jogger_expression_ecog120_automatic_gap_evidence.spec | 0 | 1 | 4 | Remove four obsolete not_stated decisions; exact source-backed values are present in master data. |
| Import regression | tests/test_jogger_expression_ecog120_automatic_elasticity.py | 0 | 1 | 0 | Assert the approved rows are already present and the import plan is idempotent. |
| Historical scope regression | tests/test_jogger_elasticity_completeness_context.py | 0 | 1 | 0 | Preserve the original 32-row historical cohort while independently asserting the four later exact Eco-G 120 automatic rows. |
| Current reporting regression | tests/test_jogger_expression_ecog120_automatic_reporting_scope.py | 0 | 1 | 0 | Update exact-scope coverage and evidence expectations to zero remaining elasticity gaps. |
| Canonical project state | project/state.json | 0 | 1 | 0 | Decrease the full-portfolio remaining technical-gap count from 27 to 23 and record the four exact resolved Jogger observations. |
| Change-impact evidence | project/packages/CHANGE_IMPACT_MATRIX_jogger_expression_ecog120_automatic_elasticity_writeback_20270101.md | 1 | 0 | 0 | Required source/master-data impact record for this corrective change. |

## Change-impact matrix

| Area | Required evidence | Result (PASS / FAIL / N/A) | Evidence (command: ... / artifact: ...) | Notes / unresolved items |
|---|---|---|---|---|
| Canonical registries | Required evidence reviewed for this package | PASS | artifact: data/master/source_configurations.csv | Observed: the two Jogger brochure relationship notes now record the exact Eco-G 120 auto column, both fuel subcolumns, fourth gear and seat-specific rows; no unrelated relationship rows changed. |
| Configuration inventory | Required evidence reviewed for this package | N/A | artifact: data/master/configurations.csv | No configuration identity, status, grade, powertrain or seat-count row is changed by this correction. |
| Portfolio summaries | Required evidence reviewed for this package | PASS | artifact: data/reporting/existing_configuration_missing_data_analysis.json | Observed: the trusted write-back report already reflects 23 remaining technical slots, four fewer than the pre-import count of 27. |
| Comparison scopes | Required evidence reviewed for this package | PASS | artifact: data/reporting/jogger_expression_ecog120_automatic_gap_evidence.spec | Observed: the four elasticity decisions are removed from the missing-evidence spec because exact source-backed observations 9371–9374 are now present. |
| Reports | Required evidence reviewed for this package | PASS | artifact: tests/test_jogger_expression_ecog120_automatic_reporting_scope.py | Observed: regression expectations now require complete technical coverage and no remaining gaps for the exact Jogger Expression automatic scope. |
| Exports and release assets | Required evidence reviewed for this package | PASS | artifact: tests/test_data_product_release.py | Observed: comparison and release consumers use the same canonical comparison-scope contract; their end-to-end build is revalidated by PR CI. |
| Historical tests | Required evidence reviewed for this package | PASS | artifact: tests/test_jogger_elasticity_completeness_context.py | Observed: the original 32-row historical source scope remains separately asserted; the four additional exact Eco-G 120 auto rows are checked by ID, fuel, gear, value and date. |
| Tooling | Required evidence reviewed for this package | N/A | artifact: tools/configuration_comparison.py | No runtime implementation or command-line behavior is changed; only stale scope data and its regression contracts are aligned. |
| Generated documentation | Required evidence reviewed for this package | N/A | artifact: README.md | No generated documentation counters or public documentation content require regeneration for this provenance/test-contract correction. |
| CI | Required evidence reviewed for this package | N/A | artifact: .github/workflows/quality.yml | Required CI results remain an external merge gate and will be checked on the exact final PR head; no workflow or branch-protection settings are changed. |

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

- Root cause: the retained page-19 evidence receipt corrected an earlier source relationship note, but the master source relationship and current gap-evidence spec still preserved the earlier incorrect Eco-G100/manual exclusion.
- Consequence: four resolved observations remained classified as missing, and import/comparison/release regression tests still asserted the pre-write-back state.
- Corrective boundary: no values, IDs, observation dates, source bytes, package manifest, approval token, or needs_review provenance metadata are changed.
- Historical boundary: the original 32-row source cohort remains a separate frozen historical assertion; the four later configuration rows are checked independently against the exact page-19 receipt.

## Closure

- Final tested head SHA: pending PR validation.
- Required checks: Python 3.10, Python 3.13, Python 3.14, Package workflow / Windows, Generated documentation / documentation-baseline --check, Repository state / project-state --check.
- Merge only after all six checks pass on the exact final head SHA, the branch is current and mergeable, and the final diff is reviewed.
- Version 1.22.0 remains paused; no release or tag is authorized.
