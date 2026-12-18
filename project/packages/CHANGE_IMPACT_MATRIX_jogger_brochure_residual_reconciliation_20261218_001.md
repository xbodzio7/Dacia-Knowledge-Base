# Change-impact matrix — Jogger brochure and configurator residual reconciliation checkpoint

## Package identity

- Package: `jogger_brochure_residual_reconciliation_20261218_001`
- Previously merged PR: #1146 (main commit `6dee85bfb9fba31c39cf5123cbe1649a54ebb14d`; exact tested head `9162b0f2eb320f944b18d666f00d864fad3e18ef`; all six required checks passed).
- Current PR: #1147 (branch `data/jogger-emergency-brake-assist-20261218`; pending creation).
- Base SHA: `6dee85bfb9fba31c39cf5123cbe1649a54ebb14d`
- Candidate head SHA: pending exact-head CI.
- Change owner: DKB autonomous maintainer.
- Sources: archived Polish Jogger brochure `src_pl_jogger_brochure_20251217` (SHA-256 `eb4d44436c314d7e38d018af68e7475f03122a27f1e3f30e768f60432d338dd6`); 22 retained 2026-08-09 Jogger configurator PDFs; current Jogger MY26 cennik `src_pl_jogger_price_my26_20261102`.
- Scope: preserve the 22 merged `steering_type` observations; add the distinct AFU/EBA emergency-brake-assist attribute and 22 standard availability records; reconcile current cennik evidence, alias mapping, completeness scopes and durable reports.

## Previously merged checkpoint — PR #1146

- Added 22 `steering_type` observations, IDs 9075–9096, for all 22 exact Jogger configurations.
- Updated four current and four historical Jogger completeness specifications and four reporting-scope tests; preserved July 2026 historical report cutoffs.
- PR #1146 merged after all six required checks passed on its exact head. Post-merge Quality and Repository Baselines also passed.

## Current PR #1147 change inventory

| Entity type | Exact IDs / paths | Added | Changed | Removed | Evidence / reason |
|---|---|---:|---:|---:|---|
| Canonical attribute | `data/master/attributes.csv#426` | 1 | 0 | 0 | New boolean `emergency_brake_assist`; distinct from `automatic_emergency_braking` (AEBS07). |
| Attribute aliases | `data/master/attribute_aliases.csv#afu,eba,brake_assist` | 3 | 0 | 0 | Read-legacy-only aliases prevent separate AFU/EBA/English duplicate attributes; new observations use the canonical code. |
| Availability records | `data/master/configuration_attribute_availability.csv#11099-11120` | 22 | 0 | 0 | One standard AFU observation per exact active Jogger configuration, source-linked to its 2026-08-09 configurator PDF page 4. |
| Import specification | `data/imports/configuration_attribute_availability/jogger-emergency-brake-assist-20260809.json` | 1 | 0 | 0 | Pins all 22 source PDFs, PDF SHA-256 values, retained page-4 text/render receipts, source links and canonical contract. |
| Importer and regression test | `tools/import_jogger_emergency_brake_assist_20260809.py`; `tests/test_jogger_emergency_brake_assist_20260809.py` | 2 | 0 | 0 | Guarded, idempotent importer and two focused tests; `--check` is read-only. |
| Completeness specifications | Four current and four historical Jogger `*_completeness.json` files | 0 | 8 | 0 | Add the new canonical equipment attribute to all eight exact reporting scopes. |
| Regression tests | Four current Jogger reporting-scope test files | 0 | 4 | 0 | Update equipment denominators, section coverage and pairwise comparison counts for one standard attribute per configuration. |
| Reports and registry | Jogger reconciliation JSON/Markdown; `data/reporting/report_registry.json` | 0 | 3 | 0 | Record AFU/EBA, cennik page-4 cross-check, recovered artifact identity, multimedia deferrals and exact input fingerprints. |
| Project state and documentation | `project/state.json`, `project/STATE_SUMMARY.md`, README, CHANGELOG, ROADMAP, SESSION_STATE, SESSION_CONTINUITY | 0 | 7 | 0 | Refresh baseline to 2,120 tests, 24,338 master rows, 11,120 availability records and 419 attributes. |
| Change-impact documentation | This matrix | 0 | 1 | 0 | Update the existing package matrix to cover the current PR and retain PR #1146 merge evidence. |

## Change-impact matrix

| Area | Required evidence | Result (PASS / FAIL / N/A) | Evidence (command: ... / artifact: ...) | Notes / unresolved items |
|---|---|---|---|---|
| Canonical registries | Exact source, attribute, configuration and source/configuration references | PASS | artifact: `data/master/attributes.csv`, `data/master/attribute_aliases.csv`, `data/master/configuration_attribute_availability.csv` | Observed: 22 active source-linked Jogger configurations; new canonical attribute ID 426; three read-only aliases; no duplicate source/configuration or attribute identities. |
| Configuration inventory | Active/inactive classification and source-backed applicability | PASS | artifact: `data/imports/configuration_attribute_availability/jogger-emergency-brake-assist-20260809.json` | Observed: all 22 configurator PDF page-4 ledger entries state AFU and separately list AEBS07; each maps to one active Jogger configuration and one active source. |
| Portfolio summaries | Derived counts reconcile with emitted records | PASS | artifact: `data/reporting/jogger_brochure_residual_reconciliation_20261218_001.json` | Observed: this PR adds 1 attribute, 3 aliases and 22 availability rows (26 master rows); combined Jogger checkpoint adds 48 master rows; Jogger availability rises to 2,092 rows across 68 attribute groups. |
| Comparison scopes | Supported inclusion and reconciled pair/scope totals | PASS | artifact: four current and four historical Jogger completeness specifications | Observed: all eight specs include `emergency_brake_assist`; four current reporting tests update equipment and section denominators plus pairwise equal counts. |
| Reports | Direct/transitive consumers reviewed; findings re-evaluated | PASS | artifact: `data/reporting/jogger_brochure_residual_reconciliation_20261218_001.md` | Observed: report records AFU/EBA as distinct from AEBS07, current cennik page-4 findings, multimedia deferrals, source artifact reuse and direct input fingerprints; registry dependencies match the report input paths. |
| Exports and release assets | Model/version/configuration coverage and deterministic outputs | N/A | artifact: `project/state.json` | No public release asset, export schema, SQLite schema or versioned product snapshot is changed by this data-only import. |
| Historical tests | Package-owned fixtures unchanged and passing | PASS | artifact: `tests/test_jogger_emergency_brake_assist_20260809.py` | Observed: two focused tests verify all 22 source/page receipts, canonical/alias contract, distinction from AEBS07, exact standard rows and idempotency; prior July closure tests remain bounded to their historical IDs. |
| Tooling | Isolated package/release tests; no real remote access | PASS | artifact: `tools/import_jogger_emergency_brake_assist_20260809.py` | Observed: guarded importer pins the retained ledger SHA, verifies PDF SHA-256, page-4 text/render hashes, source metadata, configuration links, attribute aliases, exact IDs and duplicate identities. No PDF render/extraction step is invoked. |
| Generated documentation | Canonical generators and baseline checks pass | N/A | artifact: `project/STATE_SUMMARY.md` | State and four managed documentation baseline blocks are refreshed; the final documentation-baseline check must pass on the exact PR head. |
| CI | Required checks pass on exact final head SHA | N/A | artifact: `project/SESSION_CONTINUITY.md` | PR #1147 exact-head CI is pending. Do not merge until all six required checks pass on the same head, the branch is current and mergeability is clean. |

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

## Current cennik evidence and explicit deferrals

- Recovered the already-generated Jogger MY26 cennik page-4 text from workflow run #44948446147, artifact #14725010364; page-text SHA-256 `ef1722244bcc44b17639c37750d6a94f0b923b37b83bc26ab191306ca616deb1`, render SHA-256 `820732a1720b2fbbf7df8d7818cc56b25d0656ae03e7b1e4fa9b1cce8ae83a7a`. No extraction or rendering was repeated.
- The cennik page corroborates electric power steering for Essential, Expression and Extreme, but does not state AFU/EBA. The current configurator PDF page-4 evidence is therefore used for the missing AFU feature.
- Do not map the cennik's 1/1/2 multimedia-system USB socket counts to the generic total-vehicle `usb_ports_count` attribute; rear USB-C availability is tracked separately.
- Do not import wireless smartphone replication: the current cennik states USB-only screen mirroring, while the older brochure mentions USB and Wi-Fi.
- Existing `speaker_count` and `infotainment_screen_size` observations remain reused; no duplicate import.

## Failure classification

| Failure | Category (product / stale report / brittle test / fixture leak / environment / external service) | Evidence inspected | Corrective action | Re-run result |
|---|---|---|---|---|
| PR #1146 initially treated later steering IDs as part of the July 2026 historical closure scope and had stale Jogger section denominators | stale historical scope / brittle test contract | PR #1146 Python 3.10/3.13 logs; July closure verifier; four Jogger source-coverage reports | Excluded IDs 9075–9096 from the July-dated verifiers/tests and synchronized live section counts; PR #1146 subsequently passed all six required checks and post-merge Quality/Baselines. | Resolved in merged PR #1146. |
| Current PR #1147 | not yet observed | exact-head CI pending | Diagnose only failures reported by the current exact-head run; do not repeat PDF analysis. | Pending. |

## Closure

- Final tested head SHA: pending exact-head CI.
- Required checks: Python 3.10; Python 3.13; Python 3.14; Package workflow / Windows; Generated documentation / documentation-baseline --check; Repository state / project-state --check.
- No PDF extraction or rendering was repeated. Existing brochure page reviews, configurator page ledger and cennik workflow artifact were reused.
- Merge only after all six required checks pass on the exact final head, the branch is zero commits behind main and mergeability is clean.
