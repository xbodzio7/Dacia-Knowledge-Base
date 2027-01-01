# Change-impact matrix — Full portfolio missing-value audit (Jogger Expression evidence batch)

## Package identity

- Package: `full_portfolio_missing_data_audit_20270101_001`
- Package status after this batch: active; the full 96-configuration audit is not complete
- Base SHA: `a459257d9d2d5efad6c55e9a022c8366f83bc021`
- Candidate head SHA: recorded by the final Pull Request checks
- Source evidence: official Dacia Poland live Jogger 7-seat configurator and exact Dacia Shop 5-seat vehicle-detail page, both observed 2027-01-01
- Scope: four exact Jogger Expression Eco-G 120 manual scalar values; corrected active-portfolio scope accounting; refreshed existing gap analysis. No new attributes or configurations.

## Change inventory

| Entity type | Exact IDs / paths | Added | Changed | Removed | Evidence / reason |
|---|---|---:|---:|---:|---|
| Configuration values | 9367–9370 | 4 | 0 | 0 | Centre-console variant and steering-wheel material, each separately sourced for Jogger Expression Eco-G 120 manual 5-seat and 7-seat |
| Sources | 135–136 | 2 | 0 | 0 | Current official Dacia Poland web evidence; configurator for 7-seat and Dacia Shop detail for 5-seat |
| Source mappings | 505–506 | 2 | 0 | 0 | Each source maps to its exact seat-count configuration |
| Attributes / configurations | none | 0 | 0 | 0 | Existing canonical attributes and exact active configurations only |
| Gap evidence | `jogger_ecog120_manual_gap_evidence.spec` | 0 | 1 | 4 decisions | Four Expression manual gaps are now directly sourced; three unresolved slots remain |
| Source review | `jogger_current_cennik_20261208_source_gap_review.json` | 1 | 0 | 0 | The already-reviewed Jogger MY26 cennik is recorded exhausted for nine residual slots; no re-extraction |
| Existing analysis | JSON, Markdown, metadata sidecar | 0 | 3 | 0 | Recomputed as of 2027-01-01 from current master data; no parallel report created |
| Analysis tooling | `tools/existing_configuration_missing_data_analysis.py` | 0 | 1 | 0 | Historical inactive scope references no longer inflate active portfolio counts; opt-in diagnostic output is disabled by default |
| Tests | two focused test modules | 0 | 2 | 0 | Exact source provenance and active portfolio accounting asserted |
| Project state / continuity | `project/state.json`, `SESSION_CONTINUITY.md`, `STATE_SUMMARY.md` | 0 | 3 | 0 | Full audit promoted to active and current progress recorded |

## Change-impact matrix

| Area | Required evidence | Result (PASS / FAIL / N/A) | Evidence | Notes / unresolved items |
|---|---|---|---|---|
| Canonical registries | Exact IDs, active attributes, source references and referential integrity | PASS | `data/master/sources.csv`; `source_configurations.csv`; `configuration_attribute_values.csv` | Four values use existing active attributes and exact configuration codes. Values preserve source quotation in notes; no duplicates or cross-seat transfers. |
| Configuration inventory | Active/inactive classification and exact applicability | PASS | `data/master/configurations.csv`; source capture | No model, version or configuration rows changed. The 5-seat and 7-seat source observations are separately registered and mapped. |
| Portfolio summaries | Derived counts reconcile with canonical registries | PASS | `project/state.json`; `project/STATE_SUMMARY.md` | Audit now accounts for all 96 active configurations: 86 source-scoped, four Sandero Hybrid 155 placeholder scopes, and six separately assessed Bigster automatic configurations. |
| Comparison scopes | Supported inclusion and reconciled pair/scope totals | PASS | `jogger_ecog120_manual_gap_evidence.spec`; existing analysis JSON | Jogger manual missing technical slots reduced from seven to three. Portfolio report identifies 27 remaining technical slots and 10 unique equipment gaps in the 86 source-scoped configurations. |
| Reports | Direct/transitive consumers reviewed; findings re-evaluated | PASS | `data/reporting/existing_configuration_missing_data_analysis.json`; metadata sidecar | Existing report regenerated as of 2027-01-01. Eight source candidates are explicitly exhausted; no cennik candidate is re-selected. Report remains needs_review because the four Sandero Hybrid 155 scopes have no expected slots and the six Bigster automatic technical denominator/HDC interpretation remain unresolved. |
| Exports and release assets | Model/version/configuration coverage and deterministic outputs | N/A | `data/master/configuration_attribute_values.csv` | No release asset, export definition, tag or publication changed. Version 1.22.0 remains paused. |
| Historical tests | Package-owned fixtures and exact evidence contracts | PASS | `tests/test_jogger_ecog120_manual_reporting_scope.py`; `tests/test_existing_configuration_missing_data_analysis.py` | Tests assert exact source/configuration mappings, four values, three remaining Jogger manual gaps, and 96-active portfolio accounting. |
| Tooling | Isolated tests and report generation | PASS | `tools/existing_configuration_missing_data_analysis.py` | Active-only filtering is covered by regression tests. Optional report diagnostics require an explicit environment variable and are off by default. |
| Generated documentation | Canonical state and documentation baseline | PASS | `project/STATE_SUMMARY.md`; `project/SESSION_CONTINUITY.md` | State summary regenerated from canonical state; audit remains active, not marked complete. |
| CI | Required checks on exact final head SHA | N/A | `.github/workflows/quality.yml` | Required checks remain unchanged and mandatory; final results are evaluated on the exact PR head. |

## Test-contract review

- [x] Mutable portfolio-wide counts are derived from canonical registries and current analysis output.
- [x] Exact value IDs are unique and do not consume the reserved 9363–9366 range for the separate Jogger automatic-elasticity proposal.
- [x] New source records and mappings are asserted against exact configurations and seat counts.
- [x] Existing package tests remain bounded to their own manifests and source/configuration scopes.
- [x] New values are asserted exactly once, with exact source, date and source quotation.
- [x] Historical scope files may retain inactive configurations without inflating current active-portfolio counts.
- [x] The existing missing-data report and provenance sidecar are regenerated; no new analytical report is created.
- [x] The cennik is recorded exhausted using retained evidence; no cennik or PDF is re-extracted.
- [x] Unresolved values remain unresolved; omission is not converted into `not_available`.
- [x] No release asset, tag, publication workflow or branch-protection setting is changed.

## Failure classification

| Failure | Category (product / stale report / brittle test / fixture leak / environment / external service) | Evidence inspected | Corrective action | Re-run result |
|---|---|---|---|---|
| Historical inactive configuration references were counted as current unscoped configurations | stale report / analysis logic | Existing report versus active configuration registry | Filter scope references to active configurations; add exact 96-configuration reconciliation test | Report regenerated as of 2027-01-01; required CI rerun pending |

## Closure

- This PR closes one evidence-backed Jogger Expression manual batch and corrects portfolio accounting; it does **not** complete the full audit package.
- Full audit remains active. Remaining special scope work: four Sandero Hybrid 155 configurations and six Bigster automatic configurations; then 27 technical and 10 unique equipment gaps in the 86 source-scoped configurations.
- Required checks: pending final exact-head validation.
- Release decision: no 1.22.0 publication until the complete audit and separate owner approval.
