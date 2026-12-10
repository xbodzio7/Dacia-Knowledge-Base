# Change-impact matrix — Stepway Eco-G 120 steering-wheel material

## Package identity

- Package: sandero_stepway_full_brochure_source_to_master_reconciliation_20261126_001 — steering-wheel material subpackage
- PR: #1040
- Base SHA: d586d21f729e5f44576cbeed1ed3141f797d7b50
- Candidate head SHA: pending exact-head CI after this matrix/report-fingerprint correction
- Change owner: DKB autonomous maintainer
- Source/evidence IDs: four existing exact Stepway configurator PDF source records dated 2026-08-09; page-3 ledger `project/sources/dacia-pl-configurator-native-pdf-page-ledger-20260809.json`

## Change inventory

| Entity type | Exact IDs | Added | Changed | Removed | Evidence / reason |
|---|---|---:|---:|---:|---|
| Models | Dacia Sandero Stepway III | 0 | 0 | 0 | No model identity changes |
| Versions | MY26 | 0 | 0 | 0 | No version identity changes |
| Configurations | Stepway Expression/Extreme Eco-G 120 manual/automatic (four exact codes) | 0 | 0 | 0 | Existing active configurations only; no scope expansion |
| Sources | src_pl_cfgpdf_sandero_stepway_iii_expression_ecog120_manual_20260809; src_pl_cfgpdf_sandero_stepway_iii_expression_ecog120_automatic_20260809; src_pl_cfgpdf_sandero_stepway_iii_extreme_ecog120_manual_20260809; src_pl_cfgpdf_sandero_stepway_iii_extreme_ecog120_automatic_20260809 | 0 | 0 | 0 | All four exact sources were already registered |
| Master observations | steering_wheel_material; IDs 9035–9038 | 4 | 0 | 0 | Four direct page-3 statements: “kierownica pokryta skórą ekologiczną” |
| Importer and test | tools/import_current_configurator_pdfs_completion_20260809.py; tests/test_stepway_steering_wheel_material_20261210.py | 1 | 0 | 0 | Exact four-config allowlist and isolated idempotency regression test |
| Reporting scopes | Existing default/manual/automatic Stepway scopes | 0 | 0 | 0 | No completeness scope expansion; four missing scalar observations are filled |
| Project documentation | canonical state, generated summaries, continuity, impact matrix | 1 | 5 | 0 | State baseline synchronized to 2073 tests, 24238 CSV rows and 9007 configuration values |

## Change-impact matrix

| Area | Required evidence | Result (PASS / FAIL / N/A) | Evidence (command: ... / artifact: ...) | Notes / unresolved items |
|---|---|---|---|---|
| Canonical registries | Exact IDs and referential integrity | PASS | artifact: data/master/sources.csv | Observed: all four exact source records and source-to-configuration links already exist; no registry rows or configuration identities were added. |
| Configuration inventory | Active/inactive classification and source-backed applicability | PASS | artifact: project/sources/dacia-pl-configurator-native-pdf-page-ledger-20260809.json | Observed: four exact Stepway Eco-G 120 Expression/Extreme configurations are named in the page ledger and each page 3 contains the same explicit eco-leather steering-wheel wording. |
| Portfolio summaries | Derived counts reconcile with emitted records | PASS | artifact: project/state.json | Observed: canonical baseline is 2073 tests, 24238 CSV rows and 9007 configuration values; four observations 9035–9038 are the only new master rows in this package. |
| Comparison scopes | Supported inclusion and reconciled pair/scope totals | PASS | artifact: data/reporting/configuration_completeness.json | Observed: this import fills four existing missing scalar slots without changing the declared configuration or reporting-scope membership. |
| Reports | Direct/transitive consumers reviewed; findings re-evaluated | PASS | artifact: data/reporting/sandero_stepway_page20_folded_mirror_width_semantic_resolution_20261210_001.json | Observed: DIM-004 report fingerprints were refreshed after review of the four unrelated appended rows; IDs 9030–9034 and the 1853/2012 folded/unfolded interpretation remain unchanged. The broader 2026-12-08 Stepway reconciliation report remains needs_review. |
| Exports and release assets | Model/version/configuration coverage and deterministic outputs | N/A | artifact: project/state.json | No export schema, release asset or published data product is modified by this package. |
| Historical tests | Package-owned fixtures unchanged and passing | PASS | artifact: tests/test_stepway_steering_wheel_material_20261210.py | Observed: the new test verifies exactly four source-linked values, rejects duplicate additions through a second importer run, and does not widen beyond the four named configurations. |
| Tooling | Isolated package/release tests; no real remote access | PASS | artifact: tools/import_current_configurator_pdfs_completion_20260809.py | Observed: importer uses the archived text ledger and an explicit four-configuration allowlist; regression test runs against a temporary copy of master data, with no network or remote write. |
| Generated documentation | Canonical generators and baseline checks pass | PASS | command: python tools/dkb.py documentation-baseline --check | Observed: Repository Baselines run 48630333101 completed successfully after the baseline and generated summaries were synchronized. |
| CI | Required checks pass on exact final head SHA | N/A | command: GitHub Actions required checks for PR #1040 | Exact-head Quality and Repository Baselines checks are rerunning after the report fingerprint and matrix corrections; merge remains blocked until all six required checks pass. |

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
| DIM-004 report input fingerprint changed after four new steering-material observations were appended to the shared master CSV | stale report | command: python tools/dkb.py report-freshness; artifact: data/reporting/sandero_stepway_page20_folded_mirror_width_semantic_resolution_20261210_001.json | Re-reviewed the appended rows, confirmed IDs 9030–9034 and all existing 2012 mm observations are unchanged, then refreshed only the affected CSV fingerprint and report revalidation metadata | Pending exact-head Quality rerun |
| Impact matrix did not contain the enforced template sections and rows | environment / CI contract | command: python tools/change_impact_matrix.py --base-ref origin/main --head-ref HEAD | Replaced the planning note with all required template sections, ten impact rows, ten checked test-contract items and a failure-classification record | Pending exact-head Quality rerun |

## Closure

- Final tested head SHA: pending exact-head required checks.
- Required checks: Python 3.10; Python 3.13; Python 3.14; Package workflow / Windows; Generated documentation / documentation-baseline --check; Repository state / project-state --check.
- Unresolved findings: the broader Stepway reconciliation remains needs_review for roof-rail conflict, Media Nav Live standard/optional conflict, paint-colour mapping and accessory compatibility/fitment. This PR resolves only four steering-wheel material slots.
- Merge decision and evidence: do not merge until all six required checks pass on the exact final PR head and the branch is current with main.
