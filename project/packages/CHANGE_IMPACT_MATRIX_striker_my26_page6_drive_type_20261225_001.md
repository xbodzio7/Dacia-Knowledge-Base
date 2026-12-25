# Change-impact matrix — Striker MY26 page 6 drive_type

## Package identity

- Package: `striker_my26_page6_drive_type_20261225_001`
- PR: #1262
- Source: `src_pl_striker_price_my26_20261102` (official Polish Striker MY26 cennik, page 6)
- Scope: exactly 11 approved `drive_type` observations for the 11 existing Striker configurations.
- Master target: `data/master/configuration_attribute_values.csv`; IDs 9338–9348.
- Exact approved manifest SHA-256: `f182025d1b3ecd10fb3de59b1f50fd7111837cf63021fc7a82b14e84b7bfac30`.
- Explicit exclusions: no `fuel_type`, prices, ranges, availability, source registry, configuration inventory, or other attributes.

## Change inventory

- Added exactly 11 source-backed `drive_type` observations: 8 × `4x2`, 3 × `4x4`.
- Protected write-back was performed only after the exact manifest approval was validated by the main-trusted importer and independent publisher.
- Master configuration-value count increases from 9302 to 9313; total master rows increase from 24902 to 24913.
- Existing Striker source-specific scalar observation count increases from 464 to 475; range count remains 21.
- Refreshed generated coverage evidence and repository baseline documentation. No PDF extraction, rendering, candidate generation, or Ollama rerun.
- Updated the historical Striker aggregate test from 464 to 475 while preserving its historical package-local report count of 453.

## Change-impact matrix

| Area | Impact | Result | Evidence | Notes / unresolved items |
|---|---|---|---|---|
| Canonical registries | No registry definitions changed | N/A | command: git diff -- data/master/sources.csv data/master/source_configurations.csv | No source or configuration registry mutation; existing source identity and 11 configuration links are reused. |
| Configuration inventory | No configurations added or removed | N/A | command: git diff -- data/master/configurations.csv | Exactly 11 existing Striker configurations are covered. |
| Portfolio summaries | Aggregate value totals and derived evidence counts updated | PASS | command: inspect the 11 appended master rows and regenerated baseline snapshots | Observed: exactly 11 values were appended (IDs 9338–9348); configuration-value total moves from 9302 to 9313 and total master rows from 24902 to 24913. |
| Comparison scopes | No comparison membership or scope definitions changed | N/A | command: git diff -- data/master/comparison_scopes.csv | No comparison-scope files are part of this package. |
| Reports | Generated active-evidence counts updated | PASS | artifact: data/reporting/verified_pdf_candidate_coverage_reconciliation.json | Observed: active configuration-value evidence increases by exactly 11; all retained page evidence is reused. |
| Exports and release assets | No versioned release archive or published export is changed | N/A | command: git diff -- data/products | No release asset is included in this PR. |
| Historical tests | One aggregate Striker test expectation updated | PASS | command: inspect tests/test_striker_my26_technical_data_review_20261124.py | Observed: aggregate Striker scalar values and unique IDs/codes are expected to equal 475; the earlier technical-package report's migration.scalar_values=453 remains unchanged. |
| Tooling | No importer or runtime code changed | N/A | command: git diff -- tools | Protected importer and validation behavior are unchanged. |
| Generated documentation | Baseline snapshots refreshed for the approved 11-row write-back | PASS | command: inspect README.md CHANGELOG.md project/state.json project/STATE_SUMMARY.md project/SESSION_STATE.md | Observed: documented master-row and configuration-value totals increase by 11, from 24902/9302 to 24913/9313. |
| CI | No workflow definitions or required-check configuration changed | N/A | command: git diff -- .github/workflows | Standard required checks remain enabled and must pass on the final PR head before merge. |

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

- Initial quality failure exposed a stale aggregate assertion in the historical Striker technical-review test: 464 was the pre-import count; after the already merged 11 upholstery values and this approved 11-row drive_type import, the correct source-wide count is 475. The package-local historical report count 453 remains unchanged.
- The first generated coverage snapshot was stale by 11 observations; the trusted refresh commit regenerated it from the now-current master evidence.
- The change-impact gate correctly rejected the PR because its required package-level matrix was missing. This file closes that requirement.
- No master-data values beyond the exact 11 approved drive_type observations are included.

## Closure

- Data write-back remains exactly limited to the approved 11 drive_type values.
- `fuel_type` remains excluded and must be planned as a separate package.
- Merge only after all six required checks pass on the exact final PR head and the branch is current with `main`.
