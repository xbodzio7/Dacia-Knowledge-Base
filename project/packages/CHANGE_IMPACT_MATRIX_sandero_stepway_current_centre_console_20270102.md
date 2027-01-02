# Change-impact matrix — Sandero Stepway current centre-console evidence (2027-01-02)

## Package identity

- Package: Full Portfolio Missing-Value Audit — exact current Stepway automatic centre-console facts
- PR: https://github.com/xbodzio7/Dacia-Knowledge-Base/pull/1371
- Base SHA: 13c06b86fc38d2c40ed7cf0328bac7fbd9e7a770
- Candidate head SHA: updated by the exact-head CI workflow; see PR #1371
- Change owner: DKB maintainers
- Source/evidence IDs: source 137 `src_pl_dacia_shop_sandero_stepway_expression_ecog120_auto_20270102`; source 138 `src_pl_dacia_shop_sandero_stepway_extreme_ecog120_auto_20270102`; mappings 507–508; values 9375–9376

## Change inventory

| Entity type | Exact IDs | Added | Changed | Removed | Evidence / reason |
|---|---|---:|---:|---:|---|
| Models | none | 0 | 0 | 0 | No model changes |
| Versions | none | 0 | 0 | 0 | No version changes |
| Configurations | `sandero_stepway_iii_expression_ecog120_automatic`; `sandero_stepway_iii_extreme_ecog120_automatic` | 0 | 0 | 0 | Existing exact configurations only |
| Sources | 137–138 | 2 | 0 | 0 | Separate official Dacia Shop detail pages observed 2027-01-02 |
| Source mappings | 507–508 | 2 | 0 | 0 | Each source maps to its exact grade/powertrain/transmission configuration |
| Configuration values | 9375–9376 | 2 | 0 | 0 | Existing centre_console_variant attribute and canonical value reused |
| Reporting scopes | none | 0 | 0 | 0 | Existing shared completeness scope retained |

## Change-impact matrix

| Area | Required evidence | Result (PASS / FAIL / N/A) | Evidence (command: ... / artifact: ...) | Notes / unresolved items |
|---|---|---|---|---|
| Canonical registries | Exact IDs and referential integrity | PASS | command: python tools/dkb.py package-preflight | Observed: package preflight passed and checked 128 CSV files, 759 JSON files and 5 source capture manifests; new source, mapping and value IDs are unique. |
| Configuration inventory | Active/inactive classification and source-backed applicability | PASS | artifact: data/master/source_configurations.csv | Observed: two new documents relations target only the existing Stepway Expression and Extreme Eco-G 120 automatic configurations. |
| Portfolio summaries | Derived counts reconcile with emitted records | FAIL | artifact: project/state.json | The two master values increase canonical counts; project-state baseline and generated documentation repair is pending. |
| Comparison scopes | Supported inclusion and reconciled pair/scope totals | N/A | artifact: data/reporting/configuration_completeness.json | No configuration, completeness-slot or comparison-scope membership changed. |
| Reports | Direct/transitive consumers reviewed; findings re-evaluated | FAIL | artifact: data/reporting/existing_configuration_missing_data_analysis.json | The report snapshot is dated 2027-01-01 and therefore excludes the two 2027-01-02 observations; regenerate at the current cutoff before merge and verify the exact two slots close. |
| Exports and release assets | Model/version/configuration coverage and deterministic outputs | N/A | artifact: data/master/configuration_attribute_values.csv | No release asset or export definition changed; release remains paused. |
| Historical tests | Package-owned fixtures unchanged and passing | N/A | artifact: tests/ | No historical fixtures or frozen package contracts changed; full test execution remains part of required CI. |
| Tooling | Isolated package/release tests; no real remote access | N/A | artifact: tools/existing_configuration_missing_data_analysis.py | No generator, importer or runtime code changed. |
| Generated documentation | Canonical generators and baseline checks pass | FAIL | artifact: project/STATE_SUMMARY.md | Project-state baseline and generated documentation need canonical repair after the two master values were added. |
| CI | Required checks pass on exact final head SHA | FAIL | artifact: .github/workflows/quality.yml | Required checks are not complete on the current head; merge is blocked until all six pass on one final SHA. |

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
| Change-impact validator rejected the initial abbreviated matrix | brittle test | command: python tools/change_impact_matrix.py --base-ref origin/main --head-ref HEAD | Replaced the abbreviated note with the complete enforced template and all ten checked contract items | Re-run pending |
| Project-state baseline differs after two new configuration values and associated registry rows | stale report | command: python tools/dkb.py project-state --check | Apply canonical project-state and documentation baseline generators; do not hand-edit generated blocks | Repair pending |
| Missing-data analysis still has the 2027-01-01 cutoff | stale report | artifact: data/reporting/existing_configuration_missing_data_analysis.json | Regenerate at the current cutoff and confirm exactly two technical slots close | Regeneration pending |

## Closure

- Final tested head SHA: pending
- Required checks: all six required checks must pass on the same final head SHA
- Unresolved findings: report regeneration and canonical project-state/documentation baseline repair are pending; no key-count inference is permitted
- Merge decision and evidence: do not merge until generated outputs are current and all six required checks pass on the exact final head SHA
