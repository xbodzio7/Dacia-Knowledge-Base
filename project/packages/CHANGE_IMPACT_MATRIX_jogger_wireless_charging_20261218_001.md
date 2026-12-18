# Change-impact matrix — Jogger brochure wireless charging

## Package identity

- Package: `jogger_brochure_wireless_charging_20261218_001`
- PR: #1149
- Base SHA: `d87dd4516e35fbda56297af1482cb5c4fd56e76f`
- Candidate head SHA: refresh after final commit
- Change owner: DKB autonomous maintainer
- Source: `src_pl_jogger_brochure_20251217`; archived Polish Jogger brochure dated 2025-12-17; SHA-256 `eb4d44436c314d7e38d018af68e7475f03122a27f1e3f30e768f60432d338dd6`
- Scope: all 22 exact Jogger configurations; 14 explicit standard observations and 8 reviewed unknown observations for canonical `wireless_charging`.

## Change inventory

| Entity type | Exact IDs / paths | Added | Changed | Removed | Evidence / reason |
|---|---|---:|---:|---:|---|
| Availability observations | `data/master/configuration_attribute_availability.csv` | 22 | 0 | 0 | IDs 11099–11120; 14 standard (Extreme/Journey), 8 unknown (Essential/Expression); no unavailable inference. |
| Import specification | `data/imports/brochure_technical_values/jogger-wireless-charging-20251217.json` | 1 | 0 | 0 | Exact 22 configuration/status/page mappings and retained candidate anchors. |
| Importer and regression tests | `tools/import_jogger_wireless_charging_20261218.py`; `tests/test_jogger_wireless_charging_20261218.py` | 2 | 0 | 0 | Source SHA, active source/configuration/attribute links, unique IDs/codes, exact status distribution, idempotency and negative unavailability assertion. |
| Completeness specifications | Four current and four historical Jogger `*_completeness.json` files | 0 | 8 | 0 | Add the canonical equipment attribute to all reporting scopes. |
| Reporting regression tests | Four current Jogger reporting-scope tests | 0 | 4 | 0 | Update equipment denominators, counts and comparison summaries. |
| Reports and evidence | `data/reporting/jogger_brochure_pages14_18_22_23_reconciliation_20261218_001.json`; matching Markdown | 0 | 2 | 0 | Preserve page-level source evidence, 22-row disposition and resume boundary. |
| Project state and documentation | `project/state.json`, `project/STATE_SUMMARY.md`, README, CHANGELOG, SESSION_STATE, SESSION_CONTINUITY | 0 | 6 | 0 | Baseline: 2,120 tests, 24,356 master rows, 9,087 configuration values, 11,120 availability records. |
| Change-impact documentation | This matrix | 1 | 0 | 0 | Required source/master-data impact review. |

## Change-impact matrix

| Area | Required evidence | Result (PASS / FAIL / N/A) | Evidence (command: ... / artifact: ...) | Notes / unresolved items |
|---|---|---|---|---|
| Canonical registries | Exact source, attribute, configuration and source/configuration references | PASS | artifact: data/master/configuration_attribute_availability.csv | Observed: Existing active `wireless_charging` boolean attribute and source links reused; all 22 configurations are active and linked to the brochure source. |
| Configuration inventory | Active/inactive classification and source-backed applicability | PASS | artifact: data/imports/brochure_technical_values/jogger-wireless-charging-20251217.json | Observed: Exact trim inheritance maps 8 Extreme and 6 Journey configurations to standard; 2 Essential and 6 Expression configurations are reviewed unknown. |
| Portfolio summaries | Derived counts reconcile with emitted records | PASS | artifact: project/state.json | Observed: Exactly 22 new availability rows; master totals increase from 24,334 to 24,356 and availability from 11,098 to 11,120. |
| Comparison scopes | Supported inclusion and reconciled pair/scope totals | PASS | artifact: data/reporting/jogger_ecog120_manual_completeness.json | Observed: All four current and four historical Jogger scopes include the attribute; four current reporting tests reflect the changed denominators and comparisons. |
| Reports | Direct/transitive consumers reviewed; findings re-evaluated | PASS | artifact: data/reporting/jogger_brochure_pages14_18_22_23_reconciliation_20261218_001.json | Observed: Two candidate anchors from pages 16–17 retained; pages 14–15 omissions remain unknown, not unavailable. No PDF rerender/re-extraction. |
| Exports and release assets | Model/version/configuration coverage and deterministic outputs | N/A | artifact: project/state.json | No public release schema, export schema, SQLite schema or versioned product snapshot was changed. |
| Historical tests | Package-owned fixtures unchanged and passing | PASS | artifact: data/reporting/historical/jogger_ecog120_manual_completeness.json | Observed: All four historical Jogger scopes include the source-dated availability slot; observation date 2025-12-17 precedes the reporting cutoffs. |
| Tooling | Isolated package/release tests; no real remote access | PASS | artifact: tools/import_jogger_wireless_charging_20261218.py | Observed: Importer validates source SHA, source/configuration relationships, active canonical attribute, active standard/unknown statuses, exact IDs, duplicate identities and idempotency. |
| Generated documentation | Canonical generators and baseline checks pass | PASS | artifact: project/STATE_SUMMARY.md | Observed: Canonical state and managed baseline blocks synchronized to 2,120 tests, 24,356 master rows and 11,120 availability records; final CI remains authoritative. |
| CI | Required checks pass on exact final head SHA | N/A | artifact: project/SESSION_CONTINUITY.md | Final-head CI must pass all six required checks; branch must remain current, mergeable and clean before merge. |

## Test-contract review

- [x] Mutable portfolio-wide counts are derived from canonical registries, not copied into tests as unexplained literals.
- [x] Exact counts are limited to immutable fixtures or explicitly frozen, versioned contracts.
- [x] New package records are asserted exactly once, with explicit negative checks for duplicates and `not_available`.
- [x] Aggregate counts are reconciled independently against emitted records.
- [x] Historical reporting scopes are synchronized without re-rendering or re-extracting source pages.
- [x] The final diff is reviewed against the exact base SHA.

## Failure classification

| Failure | Category (product / stale report / brittle test / fixture leak / environment / external service) | Evidence inspected | Corrective action | Re-run result |
|---|---|---|---|---|
| No Jogger wireless-charging rows existed before this package | genuine source-coverage gap | Current master availability rows and retained brochure candidate ledger | Add one 22-row source-bounded batch; retain omission as unknown, not unavailable | Pending final CI |
| Existing completeness scopes did not include wireless_charging | stale reporting scope | Four current and four historical completeness specs | Add canonical attribute to all eight specs and synchronize four current regression tests | Pending final CI |

## Closure

- Final tested head SHA: pending.
- Required checks: Python 3.10; Python 3.13; Python 3.14; Package workflow / Windows; Generated documentation / documentation-baseline --check; Repository state / project-state --check.
- No PDF extraction or rendering was repeated.
- Merge only after all six required checks pass on the exact final head, branch is zero commits behind main and mergeability is clean.
