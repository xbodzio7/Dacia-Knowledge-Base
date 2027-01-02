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
| Portfolio summaries | Derived counts reconcile with emitted records | PASS | artifact: project/state.json; artifacts: data/master/configuration_attribute_values.csv and repository baseline workflow 53277824048 | No model, version, configuration-inventory or portfolio-membership count changed. Canonical baseline counters were refreshed and validated: 9,337 configuration values and 24,962 master rows. |
| Comparison scopes | Supported inclusion and reconciled pair/scope totals | N/A | artifact: data/reporting/configuration_completeness.json | No configuration, completeness-slot or comparison-scope membership changed. |
| Reports | Direct/transitive consumers reviewed; findings re-evaluated | PASS | artifact: data/reporting/existing_configuration_missing_data_analysis.json; workflow: Quality run 53277823931 (Python 3.13/3.14 regeneration and freshness validation) | Canonical report regenerated at cutoff 2027-01-02. Missing technical slots decreased 23 → 21; missing equipment slots remain 8; candidate count decreased 8 → 7. Both Stepway automatic centre-console slots are resolved. Stepway Extreme automatic still has only `key_count` missing; Keyless Entry is not evidence of key quantity. |
| Exports and release assets | Model/version/configuration coverage and deterministic outputs | N/A | artifact: data/master/configuration_attribute_values.csv | No release asset or export definition changed; release remains paused. |
| Historical tests | Package-owned fixtures unchanged and passing | N/A | artifact: tests/test_existing_configuration_missing_data_analysis.py | No historical fixture or frozen package contract changed; full test execution remains part of required CI. |
| Tooling | Isolated package/release tests; no real remote access | N/A | artifact: tools/existing_configuration_missing_data_analysis.py | No generator, importer or runtime code changed. |
| Generated documentation | Canonical generators and baseline checks pass | PASS | artifact: project/STATE_SUMMARY.md; Repository Baselines run 53277824048 | Generated documentation baseline check passed on the exact tested head. The committed summary matches the canonical project-state baseline; no generated documentation was hand-edited. |
| CI | Required checks pass on exact final head SHA | N/A | artifact: .github/workflows/quality.yml | No CI workflow configuration changed; the six mandatory checks remain independent merge gates and must all pass on the same final head SHA. |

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
| Initial abbreviated matrix failed the enforced template validation | brittle test | command: `python tools/change_impact_matrix.py --base-ref origin/main --head-ref HEAD` | Replaced it with the complete template and all ten checked test-contract items | PASS on exact tested head; Python 3.14 job 164993367284 |
| Canonical project-state and documentation baselines needed refresh after two new configuration values | stale report | artifacts: `project/state.json`, `project/STATE_SUMMARY.md` | Applied canonical baseline refresh; no generated blocks were hand-edited | PASS; Repository Baselines run 53277824048, jobs 164993381196 and 164993381471 |
| Missing-data analysis was stale at cutoff 2027-01-01 | stale report | artifact: `data/reporting/existing_configuration_missing_data_analysis.json` | Regenerated with the canonical generator at cutoff 2027-01-02 and committed the exact generated output plus refreshed provenance | PASS; Quality run 53277823931, Python 3.13 and Python 3.14 jobs |

## Closure

- Final tested head SHA: pending the final required-check run after the report-reconciliation documentation commits; the latest PR head is authoritative.
- Required checks: the previous data head passed 6/6; all six required checks must pass again on the same latest final head SHA (Python 3.10, Python 3.13, Python 3.14, Package workflow / Windows, Generated documentation / documentation-baseline --check, Repository state / project-state --check).
- Unresolved findings: `key_count` remains missing for Stepway Extreme Eco-G 120 automatic; do not infer a key quantity from Keyless Entry. No other gap is introduced or inferred by this package.
- Merge decision and evidence: do not merge until the latest head is tested 6/6 and PR #1371 is re-fetched as open, mergeable, clean and zero commits behind current main. Use the expected-head SHA guard.
