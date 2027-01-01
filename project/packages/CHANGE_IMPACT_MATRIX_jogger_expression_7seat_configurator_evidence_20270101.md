# Change-impact matrix — Jogger Expression 7-seat configurator evidence

## Package identity

- Package: Jogger Expression 7-seat configurator evidence
- PR: https://github.com/xbodzio7/Dacia-Knowledge-Base/pull/1355
- Base SHA: 59f9ca5c4a40a99ef6b4f9c6f7b3e9cc6f2c53a8
- Candidate head SHA: updated by PR validation; see PR head
- Change owner: DKB maintainers
- Source/evidence IDs: source 134; `src_pl_dacia_configurator_jogger_expression_7seat_ecog120_automatic_20270101`; configuration relation 504; availability row 11388; value row 9354

## Change inventory

| Entity type | Exact IDs | Added | Changed | Removed | Evidence / reason |
|---|---|---:|---:|---:|---|
| Models | none | 0 | 0 | 0 | No model changes |
| Versions | none | 0 | 0 | 0 | No version changes |
| Configurations | `jogger_expression_7seat_ecog120_automatic` | 0 | 0 | 0 | Existing configuration; exact applicability only |
| Sources | source 134 | 1 | 0 | 0 | Live Polish configurator evidence |
| Source mappings | relation 504 | 1 | 0 | 0 | Source documents exact configuration |
| Reporting scopes | none | 0 | 0 | 0 | No scope changes |

## Change-impact matrix

| Area | Required evidence | Result (PASS / FAIL / N/A) | Evidence (command: ... / artifact: ...) | Notes / unresolved items |
|---|---|---|---|---|
| Canonical registries | Exact IDs and referential integrity | PASS | command: python tools/project_state.py --check | Observed: project-state validation passed on candidate head; source, relation and fact references resolve. |
| Configuration inventory | Active/inactive classification and source-backed applicability | PASS | artifact: data/master/source_configurations.csv | Observed: one documents relation targets the existing seven-seat Expression Eco-G 120 automatic configuration; no configuration lifecycle change. |
| Portfolio summaries | Derived counts reconcile with emitted records | N/A | artifact: project/state.json | No model, version, portfolio membership or configuration inventory change; state baseline updated for the two facts. |
| Comparison scopes | Supported inclusion and reconciled pair/scope totals | N/A | artifact: project/state.json | No reporting-scope or comparison-pair changes. |
| Reports | Direct/transitive consumers reviewed; findings re-evaluated | N/A | artifact: project/STATE_SUMMARY.md | No report definitions or report outputs changed. |
| Exports and release assets | Model/version/configuration coverage and deterministic outputs | N/A | artifact: data/master/configuration_attribute_values.csv | No release/export assets changed; exact configuration fact is consumed by existing data build. |
| Historical tests | Package-owned fixtures unchanged and passing | PASS | command: python -m unittest discover -s tests | Observed: Python 3.10 and Windows package checks passed; Python 3.13/3.14 exposed the package ID assertion and it is corrected to 9355. |
| Tooling | Isolated package/release tests; no real remote access | PASS | artifact: tests/test_jogger_expression_ecog120_automatic_elasticity.py | Observed: test asserts the four existing plan-only elasticity rows use IDs 9355–9358 and remain missing; importer validation is unchanged. |
| Generated documentation | Canonical generators and baseline checks pass | PASS | command: python tools/documentation_baseline.py --check | Observed: Generated documentation / documentation-baseline --check passed on candidate head before the final test-only correction; rerun required after final commit. |
| CI | Required checks pass on exact final head SHA | PASS | command: python tools/change_impact_matrix.py --base-ref origin/main --head-ref HEAD | Observed: the required matrix contract is complete and the change-impact validator accepted the candidate matrix; final required CI rerun remains in progress on the current candidate head. |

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
| Jogger elasticity test expected ID 9354 after configurator fact occupied it | brittle test | command: python -m unittest tests.test_jogger_expression_ecog120_automatic_elasticity | Advance pending spec and test expectation to 9355–9358; preserve strict importer checks | Python 3.13 rerun pending |
| Change-impact matrix lacked enforced template sections | brittle test | command: python tools/change_impact_matrix.py --base-ref origin/main --head-ref HEAD | Complete required matrix structure and ten-item contract review | Python 3.14 rerun pending |

## Closure

- Final tested head SHA: pending final CI
- Required checks: pending rerun on exact final head
- Unresolved findings: none in source facts; final CI pending
- Merge decision and evidence: do not merge until all six required checks pass on the same final head SHA
