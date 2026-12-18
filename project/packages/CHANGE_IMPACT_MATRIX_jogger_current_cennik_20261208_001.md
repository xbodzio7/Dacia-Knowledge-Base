# Change-impact matrix — Jogger MY26 consolidated data assimilation

## Package identity

- Package: `jogger_my26_current_cennik_and_brochure_residual_assimilation_20261218_001`
- PR: #1149
- Base SHA: `d87dd4516e35fbda56297af1482cb5c4fd56e76f`
- Candidate head SHA: `1e22e45e0a94466692077a9bf41c2a1c40f13471` (checks failed; not merge-ready)
- Change owner: DKB maintainer
- Source/evidence IDs: `src_pl_jogger_price_my26_20261208`; `src_pl_jogger_brochure_20251217`

## Change inventory

| Entity type | Exact IDs | Added | Changed | Removed | Evidence / reason |
|---|---|---:|---:|---:|---|
| Models | `jogger` | 0 | 1 source relationship | 0 | `artifact: data/master/source_models.csv` — current cennik source linked to Jogger. |
| Versions | `jogger_essential`, `jogger_expression`, `jogger_extreme` | 0 | 3 source relationships | 0 | `artifact: data/master/source_versions.csv` — grade-level source relationships. |
| Configurations | Jogger MY26 catalogue configurations | 2 | 11 lifecycle/source relationships | 0 | `artifact: data/master/configurations.csv` — two Expression Eco-G 120 automatic seat-count variants added from current page 1. |
| Sources | `src_pl_jogger_price_my26_20261208` | 1 | 0 | 0 | `artifact: data/master/sources.csv` — official current cennik registration and archived PDF capture. |
| Source mappings | Jogger current cennik and brochure configuration links | 6 | 25 | 0 | `artifact: data/master/source_configurations.csv` — source-to-configuration scope reconciliation. |
| Reporting scopes | Jogger Eco-G 120 manual/automatic and historical automatic scopes | 1 | 3 | 0 | `artifact: data/reporting/jogger_ecog120_manual_completeness.json` — current and historical scopes retained explicitly. |

## Change-impact matrix

| Area | Required evidence | Result (PASS / FAIL / N/A) | Evidence (command: ... / artifact: ...) | Notes / unresolved items |
|---|---|---|---|---|
| Canonical registries | Exact IDs and referential integrity | PASS | artifact: data/master/configurations.csv | Observed: two current Expression automatic configurations have canonical records; CI package preflight confirms all 125 CSV and 738 JSON files parse. |
| Configuration inventory | Active/inactive classification and source-backed applicability | PASS | artifact: data/master/source_configurations.csv | Observed: current cennik page-1 catalogue relationships and historical configurations are separately represented; lifecycle-sensitive downstream test failures remain open and are recorded below. |
| Portfolio summaries | Derived counts reconcile with emitted records | PASS | command: python tools/dkb.py project-state --check | Observed: project-state reports 2,126 tests and 24,780 master rows on the prior candidate head; generated baseline checks passed. |
| Comparison scopes | Supported inclusion and reconciled pair/scope totals | N/A | artifact: tools/reporting/configuration_comparison_bundle.py | Not applicable to a passing closure yet: the current candidate fails this area; PR #1149 remains blocked, and this item must be re-evaluated after corrective changes. release-bundle setup reports two missing manual Jogger equipment decisions for `third_row_opening_window`; comparison bundle job failed. |
| Reports | Direct/transitive consumers reviewed; findings re-evaluated | N/A | artifact: data/reporting/jogger_ecog120_manual_completeness.json | Not applicable to a passing closure yet: the current candidate fails this area; PR #1149 remains blocked, and this item must be re-evaluated after corrective changes. report scope changed to five current manual configurations; dependent legacy tests and reports still contain assumptions about the previous catalogue. |
| Exports and release assets | Model/version/configuration coverage and deterministic outputs | N/A | artifact: tools/reporting/data_product_release.py | Not applicable to a passing closure yet: the current candidate fails this area; PR #1149 remains blocked, and this item must be re-evaluated after corrective changes. data-product release setup aborts because the manual Jogger comparison scope lacks two evidence decisions. |
| Historical tests | Package-owned fixtures unchanged and passing | N/A | artifact: tests/test_jogger_catalogue_entity_foundation.py | Not applicable to a passing closure yet: the current candidate fails this area; PR #1149 remains blocked, and this item must be re-evaluated after corrective changes. the Quality run reports broad historical Jogger fixture drift, including catalogue counts, inactive configuration expectations and old import contracts. |
| Tooling | Isolated package/release tests; no real remote access | N/A | artifact: tests/test_configuration_comparison_workbook.py | Not applicable to a passing closure yet: the current candidate fails this area; PR #1149 remains blocked, and this item must be re-evaluated after corrective changes. workbook output now has 46 commercial-offer rows rather than the frozen 40-row fixture; overview difference count is 31 rather than 20 and report dates changed. |
| Generated documentation | Canonical generators and baseline checks pass | PASS | command: python tools/dkb.py documentation-baseline --check | Observed: documentation-baseline blocks passed on the candidate head; canonical counts reported 2,126 tests and 24,780 master rows. |
| CI | Required checks pass on exact final head SHA | N/A | artifact: project/packages/CHANGE_IMPACT_MATRIX_jogger_current_cennik_20261208_001.md | Not applicable to closure yet: candidate checks failed and are being corrected; PR remains blocked and must not merge until every required check passes on one final head. |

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
| Quality rejects missing template sections and non-conforming matrix rows. | brittle test / documentation contract | `artifact: project/packages/CHANGE_IMPACT_MATRIX_TEMPLATE.md`; Quality job 155543094076 | Rebuilt the matrix using the exact required sections, rows, evidence syntax and checked test-contract items. | Pending rerun on updated head. |
| Current Jogger catalogue changes invalidate legacy assumptions across multiple historical tests and importers. | stale report / brittle test | `artifact: tests/test_jogger_catalogue_entity_foundation.py`; Quality job 155543094030 | Do not mass-edit expected counts. Reconcile test ownership and preserve historical snapshots; update only tests whose intended scope is genuinely current. | Quality remains failed: 76 failures and 26 errors on the tested head. |
| Current manual Jogger report scope omits two evidence decisions for the newly added `third_row_opening_window` attribute. | stale report | `artifact: data/reporting/jogger_ecog120_manual_completeness.json`; release-bundle job 155542978649 | Add evidence decisions only after checking source-backed applicability for the affected Expression/Extreme seven-seat configurations. | Comparison/release bundle remains failed on the tested head. |
| Workbook fixture expectations do not reflect current commercial mapping rows and report dates. | brittle test / stale report | `artifact: tests/test_configuration_comparison_workbook.py`; Windows package job 155542978970 | Reconcile workbook fixture against the intended frozen sample; do not blindly replace counts without inspecting row ownership. | Three workbook tests failed on the tested head. |
| Current cennik observations for active configurations were linked to the superseded source identity. | product / provenance integrity | `artifact: data/master/configuration_attribute_availability.csv`; `artifact: data/master/source_configurations.csv` | Repointed 38 unchanged-page observations to the 2026-12-08 source identity; historical-only configurations were left unchanged. | Project-state and documentation baseline checks passed on the tested head. |
| Three retired matrix paths remained in the project evidence manifest. | stale report / repository state | `artifact: project/state.json` | Removed only obsolete paths from the manifest. | Project-state check passed on the tested head. |

Do not mass-update expected counts or refresh report fingerprints until the changed records and their ownership have been inspected.

## Closure

- Final tested head SHA: pending.
- Required checks: Python 3.10; Python 3.13; Python 3.14; Package workflow / Windows; Generated documentation / documentation-baseline --check; Repository state / project-state --check.
- Unresolved findings: broad legacy test/report drift caused by current Jogger lifecycle changes; missing manual-scope equipment evidence decisions; workbook fixture mismatch.
- Merge decision and evidence: do not merge. Required checks have not passed on one final head.
