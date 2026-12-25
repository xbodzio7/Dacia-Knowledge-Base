# Change-impact matrix — Striker MY26 page 4 upholstery

## Package identity

- Package: `striker_my26_page4_upholstery_variant_20261224_001`
- PR: #1258
- Source: `src_pl_striker_price_my26_20261102` (official Polish Striker MY26 cennik, page 4)
- Scope: exactly 11 approved `upholstery_variant` observations for the 11 Striker configurations.
- Master target: `data/master/configuration_attribute_values.csv`; IDs 9327–9337.
- Explicit exclusions: no changes to source registry, configuration inventory, prices, ranges, availability, or other attributes.

## Change inventory

- Added 11 source-backed upholstery values, one for each of the 11 documented Striker configurations.
- Updated generated repository row/value totals and the corresponding documentation/state snapshots.
- No source PDF, import specification registry, configuration/range facts, or CI workflow was changed.
- The historical Striker technical-review test previously asserted a fixed 453-row total for all Striker scalar values. The approved upholstery package adds 11 further values, so the aggregate expectation and unique-ID/code expectations are updated to 464. The historical technical-review report's own `migration.scalar_values=453` remains unchanged because it describes the earlier technical package, not the later upholstery package.

## Change-impact matrix

| Area | Impact | Result | Evidence | Notes / unresolved items |
|---|---|---|---|---|
| Canonical registries | No registry definitions changed | N/A | command: git diff -- data/master/sources.csv data/master/source_configurations.csv | No source or configuration registry mutation; source identity and 11 configuration links are reused. |
| Configuration inventory | No configurations added or removed | N/A | command: git diff -- data/master/configurations.csv | The package is scoped to the existing 11 Striker configurations. |
| Portfolio summaries | Aggregate value totals and derived evidence counts updated | PASS | command: inspect the 11 appended master rows and regenerated baseline snapshots | Observed: exactly 11 values were appended (IDs 9327–9337); configuration-value total moves from 9291 to 9302. |
| Comparison scopes | No comparison membership or scope definitions changed | N/A | command: git diff -- data/master/comparison_scopes.csv | No comparison-scope files are part of this package. |
| Reports | Only generated completeness/evidence counts affected | PASS | command: inspect data/reporting/verified_pdf_candidate_coverage_reconciliation.json | Observed: the generated active-evidence value count increases by 11; no PDF extraction or page rendering is repeated. |
| Exports and release assets | No versioned release archive or published export is changed | N/A | command: git diff -- data/products | No release asset is included in this PR. |
| Historical tests | One aggregate test expectation updated to include the 11 new rows | PASS | command: inspect tests/test_striker_my26_technical_data_review_20261124.py | Observed: aggregate Striker scalar rows and unique IDs/codes are now expected to equal 464; the earlier technical-package report count remains 453. CI must still confirm the complete suite. |
| Tooling | No importer or runtime code changed | N/A | command: git diff -- tools | The protected importer and its validation behavior are unchanged. |
| Generated documentation | Baseline snapshots refreshed for the approved 11-row write-back | PASS | command: inspect README.md CHANGELOG.md project/state.json project/STATE_SUMMARY.md project/SESSION_STATE.md | Observed: the documented master-row and configuration-value totals increase by 11, from 24891/9291 to 24902/9302. |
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

- Initial required-check failure had two causes: the PR omitted this required change-impact matrix, and the historical Striker test retained a 453-row aggregate assertion after the 11 approved upholstery rows were added.
- The test assertion is corrected to 464; the historical report's package-local 453 scalar count is intentionally preserved.
- No master-data values beyond the already approved 11 upholstery observations are authorized or included.

## Closure

- Data write-back remains exactly limited to the approved 11 upholstery values.
- The PR is not merge-ready until all six required checks pass on the exact final head SHA and the branch is current with `main`.
