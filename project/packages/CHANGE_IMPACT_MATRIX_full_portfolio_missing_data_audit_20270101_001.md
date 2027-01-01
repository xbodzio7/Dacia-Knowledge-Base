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
| Analysis tooling | `tools/existing_configuration_missing_data_analysis.py` | 0 | 1 | 0 | Historical inactive scope references no longer inflate active portfolio counts; opt-in diagnostics are disabled by default |
| Tests | two focused test modules | 0 | 2 | 0 | Exact source provenance and active portfolio accounting asserted |
| Project state / continuity | `project/state.json`, `SESSION_CONTINUITY.md`, `STATE_SUMMARY.md` | 0 | 3 | 0 | Full audit promoted to active and current progress recorded |

## Change-impact matrix

| Area | Required evidence | Result (PASS / FAIL / N/A) | Evidence (command: ... / artifact: ...) | Notes / unresolved items |
|---|---|---|---|---|
| Canonical registries | Exact IDs and referential integrity | PASS | artifact: data/master/configuration_attribute_values.csv | Observed: four new scalar records use existing active attributes, exact configuration codes and registered sources; source mappings 505–506 resolve to the matching seat-count configurations. |
| Configuration inventory | Active/inactive classification and source-backed applicability | PASS | artifact: data/master/configurations.csv | Observed: no model, version or configuration rows changed; all four values are restricted to the two exact Jogger Expression Eco-G 120 manual seat-count configurations. |
| Portfolio summaries | Derived counts reconcile with emitted records | PASS | artifact: data/reporting/existing_configuration_missing_data_analysis.json | Observed: the refreshed report accounts for 96 active configurations as 86 source-scoped + four Sandero Hybrid 155 placeholder scopes + six separately assessed Bigster automatic configurations. |
| Comparison scopes | Supported inclusion and reconciled pair/scope totals | PASS | artifact: data/reporting/jogger_ecog120_manual_gap_evidence.spec | Observed: Jogger manual missing technical slots reduce from seven to three; the 86 source-scoped portfolio retains 27 technical slots and 10 unique equipment gaps. |
| Reports | Direct/transitive consumers reviewed; findings re-evaluated | PASS | artifact: data/reporting/existing_configuration_missing_data_analysis.metadata.json | Observed: the existing analysis is regenerated as of 2027-01-01, includes the new Jogger cennik review dependency, and retains needs_review status for the unresolved portfolio boundaries. The prior configurator package receipt preserves its original fingerprints and is marked needs_review rather than silently rebased. |
| Exports and release assets | Model/version/configuration coverage and deterministic outputs | N/A | artifact: .github/workflows/publish-approved-data-product.yml | No release asset, export definition, tag or publication changed; 1.22.0 remains paused. |
| Historical tests | Package-owned fixtures unchanged and passing | PASS | artifact: tests/test_jogger_ecog120_manual_reporting_scope.py | Observed: focused tests assert all four values exactly once with source quotation/date and verify the three remaining Jogger manual gaps. |
| Tooling | Isolated package/release tests; no real remote access | PASS | artifact: tools/existing_configuration_missing_data_analysis.py | Observed: active-only scope filtering is regression-tested; report diagnostics require an explicit environment variable and are off by default. |
| Generated documentation | Canonical generators and baseline checks pass | PASS | artifact: project/SESSION_STATE.md | Observed: canonical project-state and documentation-baseline generators ran successfully; CHANGELOG, README, ROADMAP, SESSION_STATE, state.json and STATE_SUMMARY were regenerated and committed. |
| CI | Required checks pass on exact final head SHA | N/A | artifact: .github/workflows/quality.yml | No required workflow or branch-protection setting changed; six protected checks remain mandatory on the exact final head. |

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
| Change-impact matrix initially failed exact checklist/evidence syntax | brittle test | artifact: project/packages/CHANGE_IMPACT_MATRIX_full_portfolio_missing_data_audit_20270101_001.md | Align checklist wording/order and evidence/Observed fields with the canonical template | Pending rerun on final head |
| Report freshness flagged the new source review as an undeclared dependency and the previous completion receipt's old fingerprints | stale report | artifact: data/reporting/report_registry.json | Register the new source review path; mark the previous receipt needs_review while preserving its original fingerprints | Pending rerun on final head |
| Documentation baseline identified four managed files requiring regeneration | stale report | artifact: project/SESSION_STATE.md | Regenerate canonical managed documentation from the active project state | PASS — canonical generator output committed; check rerun pending |

## Closure

- This PR closes one evidence-backed Jogger Expression manual batch and corrects portfolio accounting; it does **not** complete the full audit package.
- Full audit remains active. Remaining special scope work: four Sandero Hybrid 155 configurations and six Bigster automatic configurations; then 27 technical and 10 unique equipment gaps in the 86 source-scoped configurations.
- Required checks: pending final exact-head validation.
- Release decision: no 1.22.0 publication until the complete audit and separate owner approval.
