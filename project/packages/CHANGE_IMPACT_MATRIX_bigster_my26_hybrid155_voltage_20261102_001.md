# Change-impact matrix — Bigster MY26 Hybrid 155 system voltage

## Package identity

- Package: Bigster MY26 2026-11-02 page-6 Hybrid 155 system-voltage import
- PR: #1044
- Base SHA: 4cb71378bdddc27c7ecc6b7d216ba6b60d61a4f5
- Candidate head SHA: 81a506ab81c8d7e1f93148db7f69b6536d79fddb (matrix addition requires a fresh exact-head run)
- Change owner: DKB autonomous maintainer
- Source/evidence IDs: official archived Polish Bigster MY26 cennik dated 2026-11-02; source file PDF/Cenniki/DACIA BIGSTER cennik MY26 20261102.pdf; SHA-256 592f28852118b57fe6bdef75864ea479d9e01bb9af9a166108014eff4ae85b5b; printed page 6, “Elektryfikacja”, Hybrid 155 column.

## Change inventory

| Entity type | Exact IDs | Added | Changed | Removed | Evidence / reason |
|---|---|---:|---:|---:|---|
| Models | Bigster MY26 | 0 | 0 | 0 | Existing model only |
| Versions | MY26 | 0 | 0 | 0 | Existing version only |
| Configurations | bigster_expression_hybrid155_4x2_automatic; bigster_extreme_hybrid155_4x2_automatic; bigster_journey_hybrid155_4x2_automatic | 0 | 0 | 0 | Three existing configurations receive dated technical observations |
| Sources | official 2026-11-02 Bigster price list source record | 1 | 0 | 0 | Archived official source; exact source checksum recorded above |
| Source mappings | three exact source-to-configuration document relationships | 3 | 0 | 0 | Each relationship points to one of the three named Hybrid 155 configurations |
| Reporting scopes | bigster_hybrid155_4x2_automatic_completeness.json | 1 | 0 | 0 | Exact three-configuration completeness scope added |
| Technical observations | Hybrid 155 system voltage = 280 V, one per configuration | 3 | 0 | 0 | Dated facts; prior 200 V and brochure 280 V observations preserved |

## Change-impact matrix

| Area | Required evidence | Result (PASS / FAIL / N/A) | Evidence (command: ... / artifact: ...) | Notes / unresolved items |
|---|---|---|---|---|
| Canonical registries | Exact IDs and referential integrity | PASS | artifact: data/master/sources.csv | Observed: the official 2026-11-02 price-list source is registered and the three source relationships resolve to the exact existing Hybrid 155 configurations. |
| Configuration inventory | Active/inactive classification and source-backed applicability | PASS | artifact: data/imports/configuration_values/bigster-page6-hybrid155-system-voltage-20261102.json | Observed: import contract is bounded to Expression, Extreme and Journey Hybrid 155 4x2 automatic; no configuration identities are created or removed. |
| Portfolio summaries | Derived counts reconcile with emitted records | PASS | artifact: project/state.json | Observed: canonical project-state transition self-test and transition validation passed on the candidate before this matrix-only documentation addition; three technical observations and three provenance relationships are the only intended master-data additions. |
| Comparison scopes | Supported inclusion and reconciled pair/scope totals | PASS | artifact: data/reporting/bigster_hybrid155_4x2_automatic_completeness.json | Observed: the scope is limited to the three named Hybrid 155 4x2 automatic configurations; it does not copy unrelated Eco-G scope definitions. |
| Reports | Direct/transitive consumers reviewed; findings re-evaluated | PASS | artifact: data/reporting/bigster_my26_20261102_hybrid155_voltage_import_20261212_001.json | Observed: the import report records the dated 280 V finding and exact three-configuration scope; historical 200 V price-list and 280 V brochure observations remain preserved. |
| Exports and release assets | Model/version/configuration coverage and deterministic outputs | N/A | artifact: project/state.json | No release schema or export definition was changed; the verified data-product download workflow passed on this candidate. |
| Historical tests | Package-owned fixtures unchanged and passing | PASS | artifact: tests/test_bigster_price_list_commercial_matrix_20261001_20261102.py | Observed: the older November-02 importer contract now asserts exactly the three valid Hybrid 155 configuration relationships instead of the obsolete expectation of zero relationships; Python 3.10 and 3.13 jobs passed on the pre-matrix candidate. |
| Tooling | Isolated package/release tests; no real remote access | PASS | artifact: tools/import_bigster_price_list_commercial_matrix_20261001_20261102.py | Observed: importer contract checks the exact three document relationships and retains existing October-source conditions; no remote side effects are part of the importer validation. |
| Generated documentation | Canonical generators and baseline checks pass | PASS | artifact: project/state.json | Observed: Generated documentation baseline and project-state checks passed in baseline run 48903569909 for the prior data candidate; the new matrix is documentation-only. |
| CI | Required checks pass on exact final head SHA | N/A | command: python tools/change_impact_matrix.py --base-ref origin/main --head-ref HEAD | Exact-head CI is pending after this matrix addition. No required check is waived; merge remains blocked until all six protected checks pass on the final head. |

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
| Python 3.14 Quality job failed because the PR changed source/master data without the required change-impact matrix | environment / CI contract | artifact: tools/change_impact_matrix.py | Add this complete matrix in the same PR, matching the enforced template and recording all ten impact areas and checklist items | Pending exact-head Quality rerun |
| Python 3.10 and Python 3.13 passed; Python 3.14 stopped at the matrix gate before downstream tests | CI contract | artifact: project/packages/CHANGE_IMPACT_MATRIX_TEMPLATE.md | Do not alter data or weaken the gate; rerun all protected checks after adding the matrix | Pending |

Do not mass-update expected counts or refresh report fingerprints until the changed records and their ownership have been inspected.

## Closure

- Final tested head SHA: pending exact-head rerun after this matrix commit.
- Required checks: Python 3.10; Python 3.13; Python 3.14; Package workflow / Windows; Generated documentation / documentation-baseline --check; Repository state / project-state --check.
- Unresolved findings: the separate 2026-10-01 source conflict remains deferred and is not resolved by this import. No HDC applicability or Boolean value is inferred.
- Merge decision and evidence: do not merge until all six protected checks pass on the exact final PR head.
