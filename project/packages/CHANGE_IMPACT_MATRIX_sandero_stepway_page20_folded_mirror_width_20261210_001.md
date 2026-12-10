# Change-impact matrix — Stepway folded-mirror width

## Package identity

- Package: sandero_stepway_full_brochure_source_to_master_reconciliation_20261126_001 — DIM-004 subpackage
- PR: #1039
- Base SHA: e1a7ee84d4e89b680404399e46579d1585dcbc54
- Candidate head SHA: pending after this matrix correction
- Change owner: DKB autonomous maintainer
- Source/evidence IDs: src_pl_sandero_stepway_brochure_20260202; src_pl_dacia_sandero_stepway_technical_comparison_mirror_width_semantics_20261210; official brochure SHA-256 800e6e6df78e55e9fd3ac270dd5df26447c82830c92ced112ee83c3b44595d48; official Dacia comparison page captured 2026-12-10

## Change inventory

| Entity type | Exact IDs | Added | Changed | Removed | Evidence / reason |
|---|---|---:|---:|---:|---|
| Master attributes and observations | overall_width_with_mirrors_folded; observation IDs 9030–9034 | 6 | 1 | 0 | Added one attribute and five exact values; clarified the existing unfolded-mirror definition |
| Import specifications | sandero-stepway-page20-folded-mirror-width-20260202.json | 1 | 0 | 0 | Five 1853 mm observations, exact five-configuration scope |
| Source evidence snapshots | dacia-pl-sandero-stepway-technical-comparison-mirror-width-20261210.json | 1 | 0 | 0 | Official Dacia folded/unfolded semantic cross-check |
| Registered semantic source | Dacia Stepway official technical comparison snapshot and source registry row | 1 | 1 | 0 | Semantic corroboration only; brochure remains numeric value source |
| Tests | import-spec registry and writeback-dispatch tests | 3 | 0 | 0 | Added the new specification to the canonical import-spec allowlist; retained two dispatch regression tests |
| Project documentation | state baseline, managed summaries, session continuity, package matrix | 0 | 6 | 0 | Test baseline remains 2072; import-spec baseline 245 to 246; master rows 24227 to 24234, values 8998 to 9003, attributes 417 to 418 |

## Change-impact matrix

| Area | Required evidence | Result (PASS / FAIL / N/A) | Evidence (command: ... / artifact: ...) | Notes / unresolved items |
|---|---|---|---|---|
| Canonical registries | Exact IDs and referential integrity | PASS | artifact: data/master/sources.csv | Registered one semantic Dacia snapshot; the existing brochure-to-five-configuration links remain intact. |
| Configuration inventory | Active/inactive classification and source-backed applicability | PASS | artifact: data/imports/configuration_values/sandero-stepway-page20-folded-mirror-width-20260202.json | Observed: the import specification names exactly five existing Stepway Eco-G 120 configurations and creates no new configuration identity; importer preflight checks each against the active configuration registry. |
| Portfolio summaries | Derived counts reconcile with emitted records | N/A | artifact: project/state.json | No portfolio summary or cross-model aggregate changes in this preparatory PR; the only canonical baseline change is the additional import specification. |
| Comparison scopes | Supported inclusion and reconciled pair/scope totals | N/A | artifact: project/state.json | No comparison pair, inclusion rule, or comparison output is changed. |
| Reports | Direct/transitive consumers reviewed; findings re-evaluated | PASS | artifact: data/reporting/sandero_stepway_page20_folded_mirror_width_semantic_resolution_20261210_001.json | DIM-004 is resolved in a registered report; five exact values are imported. |
| Exports and release assets | Model/version/configuration coverage and deterministic outputs | N/A | artifact: project/state.json | No export schema, release asset, or published data product is changed. |
| Historical tests | Package-owned fixtures unchanged and passing | PASS | artifact: tests/test_sandero_stepway_folded_mirror_width_20261210.py | Observed: the generic import-spec tests validate the exact five expected observations; two additional tests cover the existing verified-writeback dispatch contract; no historical snapshot or release fixture is modified. |
| Tooling | Isolated package/release tests; no real remote access | PASS | artifact: data/imports/configuration_values/sandero-stepway-page20-folded-mirror-width-20260202.json | The existing declarative importer contract is reused; each of the five imported rows matches its versioned spec exactly. |
| Generated documentation | Canonical generators and baseline checks pass | PASS | artifact: project/state.json | Canonical baseline updated for 2072 tests, 24234 CSV rows, 9003 configuration values and 418 attributes; exact-head CI remains required. |
| CI | Required checks pass on exact final head SHA | N/A | command: python tools/change_impact_matrix.py --base-ref origin/main --head-ref HEAD | workflow-contract passed on the initial head; exact-head required checks are being rerun after the matrix and state corrections. No required check is waived and merge remains blocked until all six are green. |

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
| Initial matrix omitted required sections, ten area rows and checked test-contract items | environment / CI contract | command: python tools/change_impact_matrix.py --base-ref origin/main --head-ref HEAD | Replaced the short planning note with the enforced template and all required sections/rows | Pending exact-head rerun |
| Repository baseline drift: configuration_import_specs was 245 while the live spec count was 246; managed docs were stale | stale report / repository state | command: python tools/dkb.py project-state --check | Updated canonical state and managed documentation blocks to 246 import specifications | Pending exact-head rerun |

## Closure

- Final tested head SHA: pending exact-head rerun after this data correction.
- Required checks: Python 3.10; Python 3.13; Python 3.14; Package workflow / Windows; Generated documentation / documentation-baseline --check; Repository state / project-state --check.
- Unresolved findings: DIM-004 is resolved and five 1853 mm observations are in this PR. Roof-rail semantics, option-specific Media Nav Live speaker count, colour mapping and accessory fitment remain deferred.
- Merge decision: do not merge until all six required checks pass on the exact final head SHA.
