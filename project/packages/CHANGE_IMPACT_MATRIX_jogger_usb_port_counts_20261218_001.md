# Change-impact matrix — Jogger brochure USB-C port counts

## Package identity

- Package: `jogger_brochure_usb_port_counts_20261218_001`
- PR: #1148
- Base SHA: `6dee85bfb9fba31c39cf5123cbe1649a54ebb14d`
- Candidate head SHA: `658d65d05d7fa61ba129011f52124959c696fcad` (refresh after final commit)
- Change owner: DKB autonomous maintainer
- Source: `src_pl_jogger_brochure_20251217`; archived Polish Jogger brochure dated 2025-12-17; SHA-256 `eb4d44436c314d7e38d018af68e7475f03122a27f1e3f30e768f60432d338dd6`
- Scope: exact `usb_ports_count` values for all 22 source-linked Jogger configurations, with source-page/trim mapping and current/historical completeness synchronization.

## Change inventory

| Entity type | Exact IDs / paths | Added | Changed | Removed | Evidence / reason |
|---|---|---:|---:|---:|---|
| Configuration values | `data/master/configuration_attribute_values.csv | 22 | 0 | 0 | IDs 9097–9118; Essential=1 USB-C socket, Expression/Extreme/Journey=3; observation date 2025-12-17. |
| Import specification | `data/imports/brochure_technical_values/jogger-journey-usb-ports-20251217.json | 1 | 0 | 0 | Exact page 14–17 trim grouping and all 22 configuration codes; reuses canonical `usb_ports_count`. |
| Completeness specifications | Four current and four historical Jogger `*_completeness.json` files | 0 | 8 | 0 | Add the source-scoped technical slot so valid brochure values are not treated as undeclared observations. |
| Regression tests | Four current Jogger reporting-scope tests | 0 | 4 | 0 | Update exact technical denominators, coverage and comparison summaries for the new slot. |
| Reports and evidence | `data/reporting/jogger_brochure_pages14_18_22_23_reconciliation_20261218_001.json`; matching Markdown | 2 | 0 | 0 | Preserve page-level evidence, source hash, confirmed rows, duplicate exclusions and resume boundary. |
| Project state and documentation | `project/state.json`, `project/STATE_SUMMARY.md`, README, CHANGELOG, SESSION_STATE, SESSION_CONTINUITY | 0 | 6 | 0 | Record 22 observations, remaining pages 14–18 and updated baseline: 2,118 tests, 24,334 master rows, 9,087 configuration values. |
| Change-impact documentation | This matrix | 1 | 0 | 0 | Required source/master-data impact review for the PR. |

## Change-impact matrix

| Area | Required evidence | Result (PASS / FAIL / N/A) | Evidence (command: ... / artifact: ...) | Notes / unresolved items |
|---|---|---|---|---|
| Canonical registries | Exact source, attribute, configuration and source/configuration references | PASS | artifact: data/master/configuration_attribute_values.csv | Observed: All 22 All 22 configurations already have active links to `src_pl_jogger_brochure_20251217`; existing active `usb_ports_count` attribute reused; no new configuration, source or alias created.|
| Configuration inventory | Active/inactive classification and source-backed applicability | PASS | artifact: data/imports/brochure_technical_values/jogger-journey-usb-ports-20251217.json | Observed: Page 14 Page 14 explicitly states one USB-C socket for Essential; page 15 states three for Expression; page 16 states three for Extreme; page 17 states three for Journey. Exact seat/powertrain variants are enumerated, not inferred from unrelated tabs.|
| Portfolio summaries | Derived counts reconcile with emitted records | PASS | artifact: project/state.json | Observed: Exactly 22 Exactly 22 new configuration-value rows; master totals increase from 24,312 to 24,334 rows and from 9,065 to 9,087 configuration values. No availability rows or canonical attribute rows changed.|
| Comparison scopes | Supported inclusion and reconciled pair/scope totals | PASS | artifact: data/reporting/jogger_ecog120_automatic_completeness.json | Observed: All four All four current and four historical Jogger scopes include the source-scoped `usb_ports_count` slot; four current reporting tests reflect the changed technical denominators and pair summaries.|
| Reports | Direct/transitive consumers reviewed; findings re-evaluated | PASS | artifact: data/reporting/jogger_brochure_pages14_18_22_23_reconciliation_20261218_001.json | Observed: Report reuses Report reuses the candidate ledger; no PDF rerender or re-extraction. Page 18 accessory facts remain deferred; rear USB-C component-level observations remain excluded under the existing project decision.|
| Exports and release assets | Model/version/configuration coverage and deterministic outputs | N/A | artifact: project/state.json | No public release schema, export schema, SQLite schema or versioned product snapshot was changed. Release workflows are expected to regenerate derived assets from the canonical CSVs. |
| Historical tests | Package-owned fixtures unchanged and passing | PASS | artifact: data/reporting/historical/jogger_ecog120_manual_completeness.json | Observed: All four All four historical Jogger scopes were synchronized with the dated 2025-12-17 source slot; the source observation date precedes the 2026-04-01 historical cutoffs.|
| Tooling | Isolated package/release tests; no real remote access | PASS | artifact: data/imports/brochure_technical_values/jogger-journey-usb-ports-20251217.json | Observed: The durable The durable import specification fixes the canonical attribute, source date/page, value and exact configuration list. No PDF extraction/rendering or external executor was used.|
| Generated documentation | Canonical generators and baseline checks pass | PASS | artifact: project/STATE_SUMMARY.md | Observed: State, summary State, summary and managed baseline blocks synchronized to 2,118 tests, 24,334 master rows and 9,087 configuration values; exact CI baseline checks remain authoritative.|
| CI | Required checks pass on exact final head SHA | N/A | artifact: project/SESSION_CONTINUITY.md | Final-head CI must pass all six required checks; branch must remain current, mergeable and clean before merge. |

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
| First validation imported only the six Journey values and reporting workflows rejected `usb_ports_count` as an undeclared Jogger technical slot | stale scope contract / brittle test contract | Jogger current and historical completeness specs; reporting CI | Reconciled all four brochure trim pages, expanded the import to all 22 configurations (Essential=1, other trims=3), synchronized all eight specs and four current regression tests | All four Jogger reporting workflows passed on the updated candidate |
| Repository policy rejected source/master-data changes because no package change-impact matrix was included | repository policy guard | Python 3.14 Quality log for run #50314944603 | Add this matrix with all required impact areas and test-contract checklist | Matrix added; rerun required |
| Generated baseline initially lagged the new rows | generated documentation drift | Repository Baselines run #50314944713 | Update canonical state and managed baseline blocks to 24,334 master rows and 9,087 configuration values | Documentation and project-state checks passed on the tested candidate before this matrix-only correction |

## Closure

- Final tested head SHA: pending after this matrix commit.
- Required checks: Python 3.10; Python 3.13; Python 3.14; Package workflow / Windows; Generated documentation / documentation-baseline --check; Repository state / project-state --check.
- No PDF extraction or rendering was repeated; all page-level candidate evidence and prior reviews remain the source of continuity.
- Merge only after all six required checks pass on the exact final head, the branch is zero commits behind main and mergeability is clean.
