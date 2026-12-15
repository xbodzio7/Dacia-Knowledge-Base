# Change-impact matrix — latest official cennik current-state reconciliation

## Package identity

- Package: `latest_official_cennik_current_state_reconciliation_20261215_001`
- PR: #1104
- Base SHA: `9e19adc4a36eb7d77b3c8c76be68f4dab129aa16`
- Candidate head SHA: re-fetch exact PR head after the final commit
- Change owner: DKB autonomous maintainer
- Source/evidence IDs: six current Polish MY26 cennik sources; 21 historical source records.

## Change inventory

| Entity type | Exact IDs / paths | Added | Changed | Removed | Evidence / reason |
|---|---|---:|---:|---:|---|
| Master vehicle facts | `configuration_prices.csv`, `configuration_attribute_values.csv`, `configuration_attribute_availability.csv`, `configuration_attribute_value_ranges.csv` | 0 | 0 | 0 | No vehicle fact is imported in this priority PR. |
| Source registry metadata | `data/master/sources.csv` rows 122, 124, 125, 126, 130, 131 | 0 | 6 notes | 0 | Correct stale source notes; source IDs, paths, hashes and lifecycle statuses remain unchanged. |
| Temporal source selector | `data/source_intake/official_cennik_source_priority_20261215.json` | 1 | 0 | 0 | Six current editions and 21 historical editions are classified explicitly. |
| Package manifest | `project/packages/latest-official-cennik-current-state-reconciliation-20261215.md` | 1 | 0 | 0 | Defines current-edition-first reconciliation and no-repeat boundaries. |
| Canonical state | `project/state.json` | 0 | 1 next-package selection | 0 | Replans to current cennik reconciliation by Project Owner instruction. |
| Tests | `tests/test_official_cennik_source_priority.py` | 5 test cases | 0 | 0 | Guards current identities, archive paths/hashes, historical roles and non-blocking Duster SHA gap. |
| Operating documentation | `project/START_HERE.md`, `project/DATA_COMPLETION_ACCELERATION.md`, `project/SOURCE_ASSIMILATION_STANDARD.md` | 0 | 3 | 0 | Establishes temporal roles, current-edition-first priority and reuse rules. |
| Continuity | `project/SESSION_CONTINUITY.md`, `project/SESSION_STATE.md` | 0 | 2 | 0 | Records the owner priority change and defers Duster Mini. |

## Change-impact matrix

| Area | Required evidence | Result (PASS / FAIL / N/A) | Evidence (command: ... / artifact: ...) | Notes / unresolved items |
|---|---|---|---|---|
| Canonical registries | Exact IDs and referential integrity | PASS | artifact: data/source_intake/official_cennik_source_priority_20261215.json | Observed: six current source codes resolve to registered source rows and the selector records their dates, paths and hashes. |
| Configuration inventory | Active/inactive classification and source-backed applicability | N/A | artifact: project/packages/latest-official-cennik-current-state-reconciliation-20261215.md | No configuration inventory or applicability records are changed by this source-priority PR; reconciliation is the next package. |
| Portfolio summaries | Derived counts reconcile with emitted records | N/A | artifact: project/packages/latest-official-cennik-current-state-reconciliation-20261215.md | No portfolio summary output is regenerated or modified in this PR. |
| Comparison scopes | Supported inclusion and reconciled pair/scope totals | N/A | artifact: project/packages/latest-official-cennik-current-state-reconciliation-20261215.md | No comparison scope or comparison output is changed in this PR. |
| Reports | Direct/transitive consumers reviewed; findings re-evaluated | PASS | artifact: project/packages/latest-official-cennik-current-state-reconciliation-20261215.md | Observed: affected reports are conservatively marked needs_review; the Sandero closeout report's JSON and Markdown provenance were both updated to needs_review with an explicit deferral because source-registry notes changed. The six-family residual report remains scheduled for refresh against current main, including the 2026-12-12 Bigster voltage import. |
| Exports and release assets | Model/version/configuration coverage and deterministic outputs | N/A | artifact: project/packages/latest-official-cennik-current-state-reconciliation-20261215.md | No export, release asset or consumer-facing output is changed in this PR. |
| Historical tests | Package-owned fixtures unchanged and passing | PASS | artifact: tests/test_official_cennik_source_priority.py | Observed: five focused test cases cover current-source identity and historical-source safeguards; Python 3.10 and 3.13 pass on the current head. |
| Tooling | Isolated package/release tests; no real remote access | N/A | artifact: tests/test_official_cennik_source_priority.py | No package/release tooling or remote integration behavior is changed. |
| Generated documentation | Canonical generators and baseline checks pass | PASS | artifact: project/STATE_SUMMARY.md | Observed: Repository Baselines reports project-state and documentation-baseline checks as PASS on the current head. |
| CI | Required checks pass on exact final head SHA | N/A | artifact: project/packages/CHANGE_IMPACT_MATRIX_latest_official_cennik_current_state_reconciliation_20261215_001.md | N/A: CI status is evaluated by GitHub Actions on this exact commit; the six required checks remain the merge gate and are not pre-certified by this static matrix. |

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
| Change-impact matrix did not conform to the required template | brittle test / package contract | Python 3.14 Quality log for run #49638690464 | Replace abbreviated area names with all ten exact template rows; use required evidence prefixes and observed-result notes; complete the ten-item test-contract review | CHANGE-IMPACT MATRIX: PASS on commit b3dd0027f058404a9dd0df8ffe4098e902c2427f. |

## Closure

- Final tested head SHA: re-fetch after the final commit.
- Required checks: all six must pass on the exact final PR head.
- Unresolved findings: current cennik source-to-master reconciliation is intentionally deferred to the next package; no historical source blocks current work.
- Merge decision and evidence: merge only after all six required checks pass on the exact head and GitHub reports clean mergeability.
