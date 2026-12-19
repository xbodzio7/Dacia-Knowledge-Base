# Change-impact matrix — Striker MY26 technical data and dimensions

## Package identity

- Package: `striker_my26_technical_data_review_20261124_001`
- PR: #1150
- Base SHA: `2bbaccb7f961bdca53646bc14c54bdedc719b89d`
- Validated data/code head SHA before this matrix update: `9cc127e71677cec4a132de477050ffe6972ad81b`; this closure update changes only the matrix document
- Source: `src_pl_striker_price_my26_20261102`; archived `PDF/Cenniki/striker-price.pdf`
- Source SHA-256: `d9e1e874ceaf2b65faf37650ad7be4b9a7c9710ee1d09cbdee5856c286e62d35`
- Scope: 11 exact source-linked configurations; pages 6–7

## Change inventory

| Entity type | Exact IDs | Added | Changed | Removed | Evidence / reason |
|---|---|---:|---:|---:|---|
| Scalar configuration observations | 45 scalar import specifications / 453 observations | 30 | 0 | 0 | Three declarative specs add 8 standing-kilometre, 11 minimum running-order mass and 11 maximum folded-seat cargo-volume observations; 423 earlier observations retained |
| Canonical attributes | IDs 428–429 | 2 | 0 | 0 | Distinct minimum running-order mass and maximum folded-seat cargo-volume semantics; no kerb-weight or VDA conflation |
| Bounded configuration ranges | CO2, combined consumption, maximum-power RPM | 21 | 0 | 0 | 3 range specifications; existing printed intervals remain ranges |
| Configurations / versions / sources | Existing 11 Striker configurations and registered cennik | 0 | 0 | 0 | Exact source links reused |
| Commercial items / packages / availability | Existing page-5 commercial matrix | 0 | 0 | 0 | No commercial or availability records changed |
| Reports / completeness scopes | Striker technical review and completeness JSON | 0 | 2 | 0 | Review and completeness scope updated; three previously deferred exact facts are now covered and their findings resolved |

## Change-impact matrix

| Area | Required evidence | Result (PASS / FAIL / N/A) | Evidence (command: ... / artifact: ...) | Notes / unresolved items |
|---|---|---|---|---|
| Canonical registries | Source and configuration references remain exact | PASS | artifact: data/master/source_configurations.csv | Observed: the source is linked to exactly the 11 existing Striker configurations; no model, version, configuration or source registry rows were changed |
| Configuration inventory | Configuration scope and applicability are explicit | PASS | artifact: data/reporting/striker_my26_technical_completeness_20261124.json | Observed: the technical scope contains exactly 11 source-linked configuration codes and no new configuration identities |
| Portfolio summaries | Derived totals and scopes reconcile | N/A | artifact: data/reporting/striker_my26_technical_completeness_20261124.json | No portfolio-wide summary or cross-model aggregate is changed; only the Striker package-specific technical scope is recorded |
| Comparison scopes | Comparison inputs and pairings remain valid | N/A | artifact: project/state.json | No comparison scope, pairing registry or comparison output is changed |
| Reports | Provenance, findings and direct dependencies are registered | PASS | artifact: data/reporting/striker_my26_technical_data_review_20261124_001.json | Observed: the report retains the official PDF SHA-256 and exact 11-configuration scope; three resolved findings document the 30 additional observations, while CO2 95/96, tyre fitment and interior dimensions remain deferred |
| Exports and release assets | Export schemas and release artifacts remain compatible | N/A | artifact: project/state.json | No export schema, release asset or published data product is changed |
| Historical tests | Historical fixtures and frozen baselines remain isolated | N/A | artifact: tests/test_striker_my26_technical_data_review_20261124.py | No historical snapshot or release-baseline fixture is modified; the existing Striker regression suite now asserts the 30 exact additions and explicit NC/semantic boundaries; overall test count remains 2131 |
| Tooling | Importer and package tooling contracts are preserved | N/A | artifact: tools/import_configuration_values.py | No importer implementation or shared tooling is changed; existing declarative importers are reused |
| Generated documentation | Canonical state and managed documentation are synchronized | PASS | command: python tools/dkb.py project-state --check | Observed: state.json, STATE_SUMMARY.md and all four managed documentation baseline blocks were synchronized to 24,819 master rows, 9,219 configuration values, 266 scalar import specs and 422 attributes; final-head CI must verify the generated-documentation contract |
| CI | Workflow definitions and exact-head required checks are reviewed | N/A | command: python tools/change_impact_matrix.py --base-ref origin/main --head-ref HEAD | No workflow definition is changed by this package; exact-head Quality and Repository Baselines checks remain mandatory merge gates and closure stays open until they pass |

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

| Initial failure | Category | Evidence inspected | Corrective action | Re-run result |
|---|---|---|---|---|
| Change-impact matrix absent for source/master-data changes | CI / change-impact contract | Quality run 50498287587, Python 3.14 job 155815687262 | Updated this existing Striker package matrix with the current PR identity, 30-row inventory, all ten impact areas, exact evidence and current closure boundary | Pending exact-head rerun |
| Analytical report freshness failed after the technical JSON and master CSV changed | report provenance / dependency contract | Quality run 50498572529, Python 3.13 job 155816645163 | Synchronized the Striker Markdown companion to the JSON report metadata and refreshed the Jogger report's exact `configuration_attribute_values.csv` Git blob/SHA-256 fingerprints after confirming the Striker additions are outside Jogger's scoped facts | Pending exact-head report-freshness rerun |
| Report-impact gate found the current Jogger report's JSON output changed without its Markdown companion | report output-pair contract | Quality run 50498821878, Python 3.14 job 155817451695 | Updated both Jogger JSON and Markdown outputs with a provenance-only refresh note; the 30 Striker rows are outside the Jogger scope and no Jogger facts changed | Pending exact-head report-impact rerun |
| New report lacked required report_metadata | stale report / provenance contract | Quality run 45507091941, jobs 138844983534 and 138844983870 | Add report ID, timestamp, repository, base SHA, PDF Git/SHA-256 fingerprints, scope, status and finding provenance; align Markdown parity and dependencies | Passed on data/code head `c01969f814e3670c41d3f86ce06b672ff810a953`; final-head checks rerun after this matrix-only update |
| New regression test attempted PDF text extraction without the pinned backend in the general Quality runner | test-environment / source-extraction contract | Quality run 45507548488, Python 3.10 job 138846548229 and Python 3.13 job 138846548278 | Verify PDF binary identity in the general test suite and reference the independently successful pinned source-audit artifact for page-6 extracted text | Pending exact-head rerun |
| Change-impact matrix omitted mandatory sections and area rows | tooling / CI contract | Quality run 45507091941, Python 3.14 job 138844983842 | Replace package matrix with the enforced template, all ten areas and exact checked test-contract items | Passed on data/code head `c01969f814e3670c41d3f86ce06b672ff810a953` |

## Closure

- Validated data/code head SHA before this matrix update: `9cc127e71677cec4a132de477050ffe6972ad81b`.
- Quality run #50498287587: Python 3.14 stopped at the missing-matrix gate before the test suite; the matrix was added.
- Quality run #50498572529: report freshness stopped before tests because the Striker Markdown companion and Jogger master-values fingerprint were stale; both were corrected without re-extracting source pages.
- Quality run #50498821878: report-impact required the current Jogger report's JSON and Markdown outputs to be updated together after its input fingerprint changed; both are now paired with a provenance-only note.
- Repository Baselines and all remaining required checks are pending on the final updated PR head.
- The 30 new observations are already present in branch master CSVs and three declarative specs; no PDF extraction or rendering was repeated.
- Resolved: 1000 m standing-start time for three powertrain columns, minimum mass in running order without options and maximum luggage volume with rear seats folded.
- Unresolved source findings: Hybrid 155 CO2 `95/96`, trim-level tyre fitment and unexplained interior dimensions remain explicitly deferred.
- Merge decision: do not merge until the complete exact-head CI matrix is green and no blocking review threads remain.
