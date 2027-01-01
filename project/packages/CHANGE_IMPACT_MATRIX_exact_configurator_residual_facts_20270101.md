# Change-impact matrix — Saved configurator residual facts for Stepway and Jogger

## Package identity

- Package: Exact configurator residual facts — Sandero Stepway and Jogger Eco-G 120 manual
- Base SHA: ede4c0e70326c1147fc18f672349b60a3905769f
- Candidate head SHA: recorded by the final Pull Request checks
- Source evidence: existing native PDF page ledger dated 2026-08-09; three existing source registrations and configuration mappings
- Scope: eight scalar values and ten availability records for three exact existing configurations; no new source, configuration, attribute, import specification or report

## Change inventory

| Entity type | Exact IDs | Added | Changed | Removed | Evidence / reason |
|---|---|---:|---:|---:|---|
| Configuration values | 9355–9362 | 8 | 0 | 0 | Exact page-3/page-4 text for Sandero Stepway Extreme and Jogger Extreme 5/7-seat manual PDFs |
| Availability records | 11389–11398 | 10 | 0 | 0 | Exact page-4 equipment wording for Jogger Extreme 5/7-seat manual PDFs |
| Sources | none | 0 | 0 | 0 | Reused existing source registrations |
| Source mappings | none | 0 | 0 | 0 | Reused existing source-to-configuration relations |
| Completeness scopes | configuration_completeness.json; jogger_ecog120_manual_completeness.json | 0 | 2 | 0 | Add only source/date-scoped particulate_filter technical slots for the three exact configurations |\n| Package completion receipt | project/packages/COMPLETION_RECEIPT_exact_configurator_residual_facts_20270101.json | 1 | 0 | 0 | Machine-readable package-state receipt; not an analytical report |\n| Attributes / configurations | none | 0 | 0 | 0 | Existing canonical attributes and exact configurations only |

## Change-impact matrix

| Area | Required evidence | Result (PASS / FAIL / N/A) | Evidence (command: ... / artifact: ...) | Notes / unresolved items |
|---|---|---|---|---|
| Canonical registries | Exact IDs and referential integrity | PASS | artifact: data/master/configuration_attribute_values.csv | Observed: eight scalar records use existing active attributes, exact configuration codes and existing source codes; ten availability records use existing attributes and allowed statuses. |
| Configuration inventory | Active/inactive classification and source-backed applicability | PASS | artifact: data/master/source_configurations.csv | Observed: all three configurations and their source mappings already exist; 5-seat and 7-seat evidence is kept separate. |
| Portfolio summaries | Derived counts reconcile with emitted records | N/A | artifact: project/state.json | No model, version, configuration lifecycle or portfolio-membership change. |
| Comparison scopes | Supported inclusion and reconciled pair/scope totals | PASS | artifact: data/reporting/jogger_ecog120_manual_completeness.json | Observed: source/date-scoped particulate_filter slots are included only for Jogger Extreme 5/7-seat manual and Sandero Stepway Extreme manual; no sibling configuration receives inferred applicability. |
| Reports | Direct/transitive consumers reviewed; findings re-evaluated | PASS | artifact: data/reporting/existing_configuration_missing_data_analysis.json | Observed: the existing missing-data analysis output reflects the five resolved technical slots and updated source-scoped expectations; its metadata remains needs_review. The separate PDF candidate reconciliation is preserved and flagged needs_review because candidate-level classifications were not recomputed. A registered package completion receipt was added for state validation; no new analytical report was created. |
| Exports and release assets | Model/version/configuration coverage and deterministic outputs | N/A | artifact: data/master/configuration_attribute_values.csv | No release asset or export definition changed. |
| Historical tests | Package-owned fixtures unchanged and passing | PASS | artifact: tests/test_configurator_residual_facts.py | Observed: one focused regression asserts all 18 records exactly once, including source, date, status/value and verbatim evidence notes. |
| Tooling | Isolated package/release tests; no real remote access | N/A | artifact: tools/import_current_configurator_pdfs_completion_20260809.py | No importer, validator or workflow code changed; the existing page ledger was reused without re-extraction. |
| Generated documentation | Canonical generators and baseline checks pass | PASS | artifact: project/STATE_SUMMARY.md | Observed: state summary and managed baseline blocks were regenerated from updated canonical counts and state. |
| CI | Required checks pass on exact final head SHA | N/A | artifact: .github/workflows/quality.yml | No CI workflow configuration changed; the six protected PR checks remain mandatory and are evaluated independently on the exact final head. |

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
| None observed during source reconciliation | N/A | artifact: project/sources/dacia-pl-configurator-native-pdf-page-ledger-20260809.json | No corrective action required; preserve the remaining unconfirmed fields as gaps | Not applicable |

## Closure

- Package completion receipt: `project/packages/COMPLETION_RECEIPT_exact_configurator_residual_facts_20270101.json` (registered; no analytical report added)\n- Final tested head SHA: pending Pull Request validation
- Required checks: pending exact-head execution
- Unresolved evidence: key_count remains unreported for both Jogger Extreme seat counts; Jogger Expression centre-console and steering-wheel material remain unresolved; rescue_code and glass_sunroof are not confirmed for Jogger; emergency_stop_signal is not stated in the saved configurator PDFs and is not inferred; no missing data is transferred across seat counts or powertrains.
- Merge decision: merge only after all six required checks pass on the same final head SHA
