# Change-impact matrix — Duster Mini 4×4 multimedia import

## Package identity

- Package: `duster_mini_speaker_count_import_20261211_001`
- PR: #1043
- Base SHA: `e648316e6e06551dcbbea8095988df3515388b0e`
- Candidate head SHA: pending after matrix correction and canonical Baseline Repair write-back
- Change owner: DKB autonomous maintainer
- Source/evidence: `src_pl_duster_mini_brochure_20251020`; archived PDF SHA-256 `84040b64bd67391cce4a99ada3021b0ad1a493f9430a666783e4632dd6ce85e8`; printed pages 15–17 (pages 15 and 17 reused from prior review; page 16 newly reviewed)

## Change inventory

| Entity type | Exact IDs / paths | Added | Changed | Removed | Evidence / reason |
|---|---|---:|---:|---:|---|
| Master scalar observations | `speaker_count`, `infotainment_screen_size`, IDs 9039–9050 | 12 | 0 | 0 | Six configurations have exact 6/6 coverage for both multimedia attributes; historical Journey Hybrid-G observations are separately dated to the brochure source |
| Master availability observations | IDs 11092–11098 | 7 | 0 | 0 | Seven exact Journey page-16 cells, including the powertrain-qualified adaptive-cruise-control exclusion |
| Canonical attributes/configurations | Existing attributes and six existing Duster 4×4 configurations | 0 | 0 | 0 | Existing active attributes and configuration identities reused |
| Import specifications | Eight page-specific scalar JSON specs and one availability JSON spec | 9 | 0 | 0 | Separate page/trim specs preserve exact printed evidence and disjoint ID ranges |
| Completeness scopes | Existing Mild Hybrid 130 and Hybrid-G 150 4×4 price-list scopes | 0 | 2 | 0 | Both scopes include speaker count and screen size; each attribute is 3/3 in both scopes using observations dated before the scope source dates |
| Source/configuration links | Existing six Duster Mini brochure links | 0 | 0 | 0 | All six exact source/configuration pairs already existed; no relationships duplicated |
| Reports and registry | Duster Mini JSON/Markdown report, registry dependency paths; Stepway provenance revalidation | 1 | 3 | 0 | Duster report pins exact input hashes and both direct completeness-scope inputs; shared master CSV hash refreshed in Stepway report metadata |
| Tests | Shared scalar-import test and Journey availability regression test | 1 | 1 | 0 | Exact eight scalar specs, twelve values, six-configuration coverage and seven availability records are asserted |
| Project documentation | Package manifest, state, continuity, changelog, impact matrix | 1 | 5 | 0 | State promotion is PR-bound; generated baseline files remain reserved for canonical Baseline Repair |

## Change-impact matrix

| Area | Required evidence | Result (PASS / FAIL / N/A) | Evidence (command: ... / artifact: ...) | Notes / unresolved items |
|---|---|---|---|---|
| Canonical registries | Exact source, attribute, configuration and source/configuration references | PASS | artifact: data/master/sources.csv | Observed: the archived PDF SHA-256 matches the registered source; all six source/configuration pairs already exist; no source, attribute or configuration identities were created. |
| Configuration inventory | Active/inactive classification and exact applicability | PASS | artifact: data/imports/configuration_values/duster-mini-page16-journey-speaker-count-20251020.json | Observed: eight scalar import specs cover six exact 4×4 configurations, two attributes and the printed page split; no cross-powertrain or cross-trim projection is used. |
| Portfolio summaries | Derived counts reconcile with emitted records | PASS | artifact: data/reporting/duster_mini_speaker_count_import_20261211_001.json | Observed: the registered report reconciles twelve scalar observations and seven availability records; both multimedia attributes have 6/6 brochure coverage. |
| Comparison scopes | Supported inclusion and reconciled pair/scope totals | PASS | artifact: data/reporting/duster_mildhybrid130_4x4_completeness.json | Observed: both existing price-list scopes contain speaker_count and infotainment_screen_size, each with 3/3 present; Configuration Comparison Bundle and Versioned Data Product Release passed on the candidate head before this matrix-only correction. |
| Reports | Direct/transitive consumers reviewed; findings re-evaluated | PASS | artifact: data/reporting/duster_mini_speaker_count_import_20261211_001.json | Observed: the Duster report is registered, has matching JSON/Markdown metadata, pins exact Git blob SHA and SHA-256 for all inputs, and lists the two direct completeness-scope dependencies; the portfolio backlog remains needs_review until its dedicated refresh package. |
| Exports and release assets | Model/version/configuration coverage and deterministic outputs | N/A | artifact: project/state.json | No export schema or release manifest is changed by this import; the versioned data-product build-and-verify workflow passed on the candidate head. |
| Historical tests | Package-owned fixtures unchanged and passing | PASS | artifact: tests/test_configuration_value_import_specs.py | Observed: scalar regression coverage checks all eight page-specific specs, twelve exact values, six speaker counts and six screen sizes; the dedicated availability test checks all seven page-16 records and source links. |
| Tooling | Isolated import and completeness contracts | PASS | artifact: tools/import_configuration_values.py | Observed: the generic importer validates registered source identity, exact value rows, ID ranges and idempotency; the availability contract checks exact master rows and source/configuration links. |
| Generated documentation | Canonical generators and baseline checks pass | N/A | artifact: .github/workflows/baseline-repair.yml | Generated baseline files are deliberately not hand-edited. The approved Baseline Repair workflow must regenerate state and documentation baselines after the final data changes; the documentation-baseline check remains a merge gate. |
| CI | Required checks pass on exact final head SHA | N/A | artifact: project/state.json | Baseline Repair has not yet been run on the final head. Merge remains blocked until all six required checks pass on the exact final head and the branch is zero commits behind main. |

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
| Portfolio missing-data snapshot predates the Duster Mini import | stale report | `data/reporting/existing_configuration_missing_data_analysis.metadata.json` | Preserve `needs_review`; regenerate the canonical portfolio backlog in the next dedicated package rather than relabeling the old snapshot current | Deferred explicitly; no stale totals are reused |
| Change-impact matrix did not satisfy the repository's exact evidence template | tooling / CI contract | Quality run #48832214762, Python 3.14 job #150149421106 | Replaced the abbreviated matrix with the ten required areas, evidence prefixes, observed outcomes and exact ten-item test-contract list | Pending next exact-head Quality run |

## Closure

- Final tested head SHA: pending after this matrix correction and Baseline Repair write-back.
- Required checks: Python 3.10; Python 3.13; Python 3.14; Package workflow / Windows; Generated documentation / documentation-baseline --check; Repository state / project-state --check.
- Unresolved: the committed portfolio missing-data report must be regenerated after this import; Baseline Repair remains required.
- Merge decision: do not merge until Baseline Repair has updated generated files and all six required checks pass on the exact final head.
