# Change-impact matrix — Striker MY26 page-6 fuel_type approved write-back

## Package identity

- Package: `striker_my26_page6_fuel_type_20261225_001`
- PR: #1268 (corrective CI follow-up)
- Source: `src_pl_striker_price_my26_20261102` (official Polish Striker MY26 cennik, page 6)
- Scope: exactly 5 approved `fuel_type` observations for the five existing mild hybrid-G 140 configurations.
- Master target: `data/master/configuration_attribute_values.csv`; IDs 9349–9353.
- Approved manifest SHA-256: `16e56a01436e5e9ff32a582342e3b3b45d863c5d5992ac69721f8c40106f17f0`.
- Exact source text/value: `Benzyna + LPG` → existing canonical enum `lpg_petrol`.
- Explicit exclusions: six Hybrid 150/155 configurations with `Benzyna + elektryczny`; no prices, ranges, availability, source registry or configuration inventory changes.

## Change inventory

- Added exactly five source-backed scalar observations for the five listed mild hybrid-G 140 configurations.
- Protected write-back was performed only after the exact manifest approval was validated by the main-trusted importer and independent publisher.
- Configuration-value count increases from 9313 to 9318; total master rows increase from 24913 to 24918.
- Existing Striker source-specific scalar observation count increases from 475 to 480; range count remains 21.
- Refreshed generated coverage evidence and repository baseline documentation. No PDF extraction, rendering, candidate generation or Ollama rerun.

## Change-impact matrix

| Area | Impact | Result | Evidence | Notes / unresolved items |
|---|---|---|---|---|
| Canonical registries | Existing attribute, enum, source and source/configuration identities reused | N/A | command: git diff -- data/master/attributes.csv data/master/enums/fuel_types.csv data/master/sources.csv data/master/source_configurations.csv | No registry definitions changed; active `fuel_type`, `lpg_petrol`, source identity and five configuration links already existed. |
| Configuration inventory | No configurations added or removed | N/A | command: git diff -- data/master/configurations.csv | Exactly five existing active mild hybrid-G 140 configurations are covered; six Hybrid 150/155 configurations remain excluded. |
| Portfolio summaries | Aggregate value totals and derived evidence counts updated | PASS | artifact: data/master/configuration_attribute_values.csv | Observed: exactly five values were appended (IDs 9349–9353); configuration values increase by five to 9318 and total master rows to 24918. |
| Comparison scopes | No comparison membership or scope definitions changed | N/A | command: git diff -- data/master/comparison_scopes.csv | No comparison-scope files are part of this package. |
| Reports | Generated active-evidence count updated | PASS | artifact: data/reporting/verified_pdf_candidate_coverage_reconciliation.json | Observed: active configuration-value evidence increases from 7943 to 7948; source PDF evidence is reused without re-extraction. |
| Exports and release assets | No versioned release archive or published export is changed | N/A | command: git diff -- data/products | No release asset is included in this PR. |
| Historical tests | Striker source-scoped aggregate expectation updated to include five approved rows | PASS | artifact: tests/test_striker_my26_technical_data_review_20261124.py | Observed: source-wide scalar count and unique IDs/codes are expected to equal 480; the historical package-local migration count 453 remains unchanged. |
| Tooling | No importer or runtime code changed | N/A | command: git diff -- tools | Protected importer and validation behavior are unchanged. |
| Generated documentation | Baseline snapshots refreshed for the approved five-row write-back | PASS | command: inspect README.md CHANGELOG.md project/state.json project/STATE_SUMMARY.md project/SESSION_STATE.md | Observed: documented master-row and configuration-value totals increase by five, from 24913/9313 to 24918/9318. |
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

| Failure | Category (product / stale report / brittle test / fixture leak / environment / external service) | Evidence inspected | Corrective action | Re-run result |
|---|---|---|---|---|
| The source-scoped Striker technical-review test still expected 475 scalar observations after the five approved fuel_type rows were published. | brittle test | Python 3.10 and 3.13 Quality logs; tests/test_striker_my26_technical_data_review_20261124.py; exact master rows 9349–9353 | Updated the source-wide scalar count and unique-ID/code expectations from 475 to 480; retained the historical package-local migration count 453. | Pending exact-head CI. |
| The change-impact guard did not recognize the original matrix because it was nested inside the package directory rather than at the required root-level filename. | CI / change-impact contract | tools/change_impact_matrix.py; Python 3.14 Quality log; project/packages/CHANGE_IMPACT_MATRIX_TEMPLATE.md | Added this template-compliant root-level matrix with all ten required areas and the exact checked test-contract items. | Pending exact-head CI. |

## Closure

- Master-data scope remains exactly the five approved `fuel_type=lpg_petrol` values (IDs 9349–9353).
- No additional master-data writes or source extraction are included in this corrective follow-up.
- Merge only after all six required checks pass on the exact final PR head and the branch is current with `main`.
