# Change-impact matrix — Jogger Expression Eco-G 120 Automatic elasticity

## Package identity

- Package: jogger_expression_ecog120_automatic_elasticity_20261227_001
- PR: #1327
- Base SHA: 751d23fb583013a77a879068aa7d4330e262974c
- Candidate head SHA: pending exact-head validation after this commit
- Change owner: DKB autonomous maintainer
- Source/evidence IDs: src_pl_jogger_brochure_20251217; retained official brochure page 19; candidate IDs 9354–9357; approved manifest SHA-256 22be49fd28c3f604357b987bf45cac2899719e0571514df302e8470912d2cba1

## Change inventory

| Entity type | Exact IDs | Added | Changed | Removed | Evidence / reason |
|---|---|---:|---:|---:|---|
| Models | Jogger | 0 | 0 | 0 | Existing model only |
| Versions | Existing active Jogger version | 0 | 0 | 0 | No version identity change |
| Configurations | jogger_expression_5seat_ecog120_automatic; jogger_expression_7seat_ecog120_automatic | 0 | 0 | 0 | Existing active configurations receive four dated observations |
| Sources | src_pl_jogger_brochure_20251217 | 0 | 0 | 0 | Existing registered official Polish brochure source; retained page-19 evidence reused |
| Source mappings | Four exact configuration/fuel/gear observation relationships | 0 | 0 | 0 | Four rows point to the exact two configurations, LPG/petrol, gear 4 |
| Reporting scopes | Existing Jogger Expression Eco-G 120 automatic completeness scope | 0 | 1 | 0 | Four missing elasticity slots become present; no unrelated scope is widened |
| Technical observations | IDs 9354–9357; elasticity_80_120 values 8.3, 9.2, 8.7, 9.5 | 4 | 0 | 0 | Exact page-19 Eco-G 120 auto LPG/Benzyna columns and matching five-/seven-seat rows |

## Change-impact matrix

| Area | Required evidence | Result (PASS / FAIL / N/A) | Evidence (command: ... / artifact: ...) | Notes / unresolved items |
|---|---|---|---|---|
| Canonical registries | Exact IDs and referential integrity | PASS | artifact: data/master/configuration_attribute_values.csv | Observed: the candidate diff adds exactly IDs 9354–9357 with the expected two configuration codes, elasticity_80_120 attribute, LPG/petrol fuel codes, fourth gear and values 8.3/9.2/8.7/9.5; no model/configuration/source registry identity is added or removed. |
| Configuration inventory | Active/inactive classification and source-backed applicability | PASS | artifact: project/state.json | Observed: the active package scope names exactly the existing five- and seven-seat Expression Eco-G 120 automatic configurations; no TCe, manual Eco-G, Hybrid or other Jogger configurations are included. |
| Portfolio summaries | Derived counts reconcile with emitted records | PASS | command: python tools/existing_configuration_missing_data_analysis.py --reports-only | Observed: the exact-head Quality job regenerated the portfolio analysis and reduced unique/missing technical slots from 36 to 32; the two Jogger configurations each changed from two missing elasticity slots to zero. |
| Comparison scopes | Supported inclusion and reconciled pair/scope totals | PASS | artifact: tests/test_jogger_expression_ecog120_automatic_reporting_scope.py | Observed: package regression expectations now require 114/114 technical records, zero technical gaps and a zero-gap five-/seven-seat comparison evidence summary; unrelated configurations remain outside this package scope. |
| Reports | Direct/transitive consumers reviewed; findings re-evaluated | PASS | artifact: data/reporting/existing_configuration_missing_data_analysis.json | Observed: the generated report diff removes exactly the four newly satisfied Jogger elasticity slots and updates portfolio missing technical totals from 36 to 32; refreshed JSON and Markdown outputs are included in this PR. |
| Exports and release assets | Model/version/configuration coverage and deterministic outputs | N/A | artifact: project/state.json | No export schema, release manifest or buyer-facing asset is changed by this four-observation package. |
| Historical tests | Package-owned fixtures unchanged and passing | N/A | artifact: tests/test_jogger_expression_ecog120_automatic_elasticity.py | Package-owned regression assertions were updated to expect the four exact existing rows; exact-head execution remains pending and is required before merge. |
| Tooling | Isolated package/release tests; no real remote access | N/A | artifact: project/packages/jogger_expression_ecog120_automatic_elasticity_20261227_001/import-plan.json | No importer or orchestration code is changed in this publication PR; protected-import execution and publisher provenance were verified by the successful apply/publisher workflow. |
| Generated documentation | Canonical generators and baseline checks pass | N/A | artifact: project/state.json | Generated counters are synchronized to 24,922 rows and 9,322 configuration values in the candidate; exact-head generated-documentation check remains pending. |
| CI | Required checks pass on exact final head SHA | N/A | command: python tools/change_impact_matrix.py --base-ref origin/main --head-ref HEAD | Exact-head CI is pending after this matrix and report refresh. No required check is waived; merge remains blocked until all six protected checks pass on one final head. |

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
| Python 3.14 stopped at the mandatory matrix gate because the first publication candidate lacked its package-scoped matrix | environment | artifact: tools/change_impact_matrix.py | Add this complete matrix with all ten impact areas, exact sections and ten checked test-contract items | Pending exact-head rerun |
| Python 3.13 detected stale committed portfolio missing-data outputs after the four Jogger rows were published | stale report | command: python tools/existing_configuration_missing_data_analysis.py --reports-only | Regenerate the portfolio analysis from the candidate master data and commit the updated JSON/Markdown report pair | Regenerated output committed in this PR; pending exact-head freshness validation |

Do not mass-update expected counts or refresh report fingerprints until the changed records and their ownership have been inspected.

## Closure

- Final tested head SHA: pending exact-head rerun after this matrix and report refresh.
- Required checks: Python 3.10; Python 3.13; Python 3.14; Package workflow / Windows; Generated documentation / documentation-baseline --check; Repository state / project-state --check.
- Unresolved findings: exact-head full CI has not yet passed; no additional master-data scope is authorized.
- Merge decision and evidence: do not merge until all six protected checks pass on the exact final PR head.
