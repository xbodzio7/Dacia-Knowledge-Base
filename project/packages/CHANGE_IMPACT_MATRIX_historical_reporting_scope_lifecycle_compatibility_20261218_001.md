# Change-impact matrix — historical configuration reporting across lifecycle changes

## Package identity

- Package: `historical_reporting_scope_lifecycle_compatibility_20261218_001`
- PR: #1149
- Base SHA: `d87dd4516e35fbda56297af1482cb5c4fd56e76f`
- Candidate head SHA: refresh on final PR head
- Scope: preserve explicitly selected historical configuration reporting when configurations are currently inactive, without weakening current active-scope validation or changing master configuration statuses.

## Change inventory

| Entity type | Exact paths | Added | Changed | Removed | Evidence / reason |
|---|---|---:|---:|---:|---|
| Scope resolver | `tools/reporting/configuration_scope.py` | 0 | 1 | 0 | Supports explicit `configuration_status: any` for historical mixed-status subsets. |
| Scope runtime adapter | `tools/reporting/configuration_scope_runtime.py` | 0 | 1 | 0 | Temporarily exposes only explicitly selected rows under the sentinel status to legacy report collectors; does not mutate master CSVs. |
| Historical reporting specs | Four files under `data/reporting/historical/jogger_*_completeness.json` | 0 | 4 | 0 | Historical scopes use `any` because current lifecycle status may differ from the historical report's as-of date. |
| Regression tests | `tests/test_reporting_configuration_scope.py` | 1 | 0 | 0 | Covers mixed active/inactive historical scope, explicit selection filtering and strict active-scope rejection. |
| State and baseline documentation | `project/state.json`, README, CHANGELOG, STATE_SUMMARY, SESSION_STATE, ROADMAP, SESSION_CONTINUITY | 0 | 7 | 0 | Records three new regression tests and preserves current master baseline. |

## Change-impact matrix

| Area | Required evidence | Result (PASS / FAIL / N/A) | Evidence (command: ... / artifact: ...) | Notes / unresolved items |
|---|---|---|---|---|
| Current active scopes | Current specs must still reject inactive configurations | PASS | artifact: tests/test_reporting_configuration_scope.py | Observed: regression test asserts an active-only scope rejects an inactive configuration. |
| Historical scopes | Explicit historical configuration membership survives later current-status changes | PASS | artifact: data/reporting/historical/jogger_ecog120_manual_completeness.json | Observed: historical Jogger scopes now declare `any`; membership remains an explicit finite list and is not auto-enrolled. |
| Data integrity | No configuration master status or source observation is changed by reporting runtime | PASS | artifact: tools/reporting/configuration_scope_runtime.py | Observed: temporary in-memory reader returns only selected rows with sentinel status; source files remain unchanged. |
| Reporting semantics | Current and historical scopes disclose selected and excluded configurations | PASS | artifact: tools/reporting/configuration_scope.py | Observed: `any` scope disclosure lists all repository configurations and keeps the selected subset explicit. |
| Regression coverage | Mixed-status and strict-active behavior covered | PASS | artifact: tests/test_reporting_configuration_scope.py | Observed: three tests cover mixed active/inactive selection, reader filtering and active-only rejection. |
| Generated documentation | Test baseline and state remain synchronized | PASS | artifact: project/state.json | Observed: test baseline increases by three to 2,125; master-data counters are unchanged by this tooling fix. |
| CI | Required checks on exact final head | N/A | artifact: project/SESSION_CONTINUITY.md | Final-head CI must pass all six required checks after the resolver change. |

## Failure classification

| Failure | Category (product / stale report / brittle test / fixture leak / environment / external service) | Evidence inspected | Corrective action | Re-run result |
|---|---|---|---|---|
| Historical Jogger reports failed after Journey/TCe/Essential-seven-seat configurations were retired in current catalogue | brittle test / reporting-scope contract | Workflow logs for historical reporting jobs; explicit historical specs and current configuration statuses | Introduced explicit `any` status mode for historical scopes while keeping active-only scopes strict; added three regression tests | Pending final CI |

## Closure

- No master data or current configuration statuses were modified by this fix.
- Historical reports retain their original explicit configuration lists and as-of dates.
- Merge only after all six required checks pass on the exact final PR head.
