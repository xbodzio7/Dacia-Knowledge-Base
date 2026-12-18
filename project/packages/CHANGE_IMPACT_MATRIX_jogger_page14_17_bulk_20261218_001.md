# Change-impact matrix — Jogger brochure pages 14–17 residual bulk import

## Package identity

- Package: `jogger_brochure_pages14_17_residual_bulk_20261218_001`
- PR: #1149
- Base SHA: `d87dd4516e35fbda56297af1482cb5c4fd56e76f`
- Candidate head SHA: refresh after final commit
- Change owner: DKB autonomous maintainer
- Source: `src_pl_jogger_brochure_20251217`; archived Polish Jogger brochure dated 2025-12-17; SHA-256 `eb4d44436c314d7e38d018af68e7475f03122a27f1e3f30e768f60432d338dd6`
- Scope: source-backed availability for cargo cover and front 12 V socket; third-row folding values for seven-seat configurations; exact configuration-level evidence on pages 14–17.

## Change inventory

| Entity type | Exact IDs / paths | Added | Changed | Removed | Evidence / reason |
|---|---|---:|---:|---:|---|
| Availability observations | `data/master/configuration_attribute_availability.csv` | 110 | 0 | 0 | IDs 11121–11230; cargo cover 22, front 12 V socket 22, optional spare wheel 22, roof rails 22 and modular roof rails 22. |
| Technical values | `data/master/configuration_attribute_values.csv` | 11 | 0 | 0 | IDs 9119–9129; third-row folding value for all 11 seven-seat configurations. |
| Canonical attribute | `data/master/attributes.csv` | 1 | 0 | 0 | ID 426, `front_12v_socket`; distinct from `boot_12v_socket`. |
| Import specification, importer and tests | `data/imports/brochure_technical_values/jogger-page14-17-residual-20251217.json`; `tools/import_jogger_brochure_page14_17_residual_20261218.py`; matching test | 3 | 0 | 0 | Exact source/configuration mappings, unique IDs, duplicate checks, status distributions and idempotency. |
| Completeness specifications | Four current and four historical Jogger `*_completeness.json` files | 0 | 8 | 0 | Add cargo_cover/front_12v_socket equipment scope and third_row_folding technical slot with five-seat non-applicability. |
| Reporting regression tests | Four current Jogger reporting-scope tests | 0 | 4 | 0 | Update exact technical/equipment denominators, unknown/not-applicable counts, source coverage sections and pair summaries. |
| Reports and evidence | `data/reporting/jogger_brochure_pages14_18_22_23_reconciliation_20261218_001.json`; matching Markdown | 0 | 2 | 0 | Record all new dispositions and unresolved YouClip mappings; preserve the 189-candidate residual boundary. |
| Project state and documentation | `project/state.json`, `project/STATE_SUMMARY.md`, README, CHANGELOG, SESSION_STATE, SESSION_CONTINUITY | 0 | 6 | 0 | Baseline: 2,122 tests, 24,478 master rows, 9,098 configuration values, 11,230 availability records and 419 attributes. |
| Change-impact documentation | This matrix | 1 | 0 | 0 | Required source/master-data impact review. |

## Change-impact matrix

| Area | Required evidence | Result (PASS / FAIL / N/A) | Evidence (command: ... / artifact: ...) | Notes / unresolved items |
|---|---|---|---|---|
| Canonical registries | Exact source, attribute, configuration and source/configuration references | PASS | artifact: data/master/attributes.csv | Observed: Existing active cargo_cover and third_row_folding attributes reused; new front_12v_socket boolean registered in Electric System; all 22 configurations already have active brochure source links. |
| Configuration inventory | Active/inactive classification and source-backed applicability | PASS | artifact: data/imports/brochure_technical_values/jogger-page14-17-residual-20251217.json | Observed: 22 exact configurations mapped. Cargo cover: 11 standard, 3 optional, 1 explicitly not_available, 7 unknown. Front socket: 22 standard. Spare wheel: 22 optional. Roof rails: 22 standard; modular roof rails: 20 standard and 2 unknown. Third-row folding: 11 values and 11 five-seat not_applicable. |
| Portfolio summaries | Derived counts reconcile with emitted records | PASS | artifact: project/state.json | Observed: 110 availability rows, 11 technical values and one new attribute; baseline increases from 24,356 to 24,478 master rows, 11,120 to 11,230 availability records and 9,087 to 9,098 configuration values. |
| Comparison scopes | Supported inclusion and reconciled pair/scope totals | PASS | artifact: data/reporting/jogger_ecog120_manual_completeness.json | Observed: All four current and four historical scopes include the two equipment attributes and third_row_folding slot; five-seat configurations are explicitly not applicable for third-row folding. |
| Reports | Direct/transitive consumers reviewed; findings re-evaluated | PASS | artifact: data/reporting/jogger_brochure_pages14_18_22_23_reconciliation_20261218_001.json | Observed: Source candidate anchors and exact page/trim evidence retained. YouClip mounting-point count and phone-holder equivalence remain unresolved and are not imported. The 189-candidate pages 14–17 ledger is only partially reconciled; remaining work stays open. |
| Exports and release assets | Model/version/configuration coverage and deterministic outputs | N/A | artifact: project/state.json | No public release schema, export schema, SQLite schema or versioned product snapshot was changed. |
| Historical tests | Package-owned fixtures unchanged and passing | PASS | artifact: data/reporting/historical/jogger_ecog120_manual_completeness.json | Observed: All four historical Jogger scopes synchronized; observation date 2025-12-17 precedes the reporting cutoffs. |
| Tooling | Isolated package/release tests; no real remote access | PASS | artifact: tools/import_jogger_brochure_page14_17_residual_20261218.py | Observed: Importer validates archived PDF SHA, active source/configuration/attribute links, unique IDs and observation identities, exact status distributions and idempotency across both master CSVs. |
| Generated documentation | Canonical generators and baseline checks pass | PASS | artifact: project/STATE_SUMMARY.md | Observed: State and managed baseline blocks synchronized to 2,122 tests, 24,478 master rows, 9,098 configuration values, 11,230 availability records and 419 attributes; final CI remains authoritative. |
| CI | Required checks pass on exact final head SHA | N/A | artifact: project/SESSION_CONTINUITY.md | Final-head CI must pass all six required checks; branch must remain current, mergeable and clean before merge. |

## Test-contract review

- [x] Mutable portfolio-wide counts are derived from canonical registries, not copied into tests as unexplained literals.
- [x] Exact source-backed records are asserted once, with duplicate and idempotency checks.
- [x] Explicit non-availability is used only for the Essential seven-seat cargo-cover restriction; omitted Extreme/Journey seven-seat coverage remains unknown.
- [x] Front cabin 12 V socket is not conflated with the luggage-compartment socket.
- [x] Third-row folding is not projected onto five-seat configurations.
- [x] Historical completeness scopes and tests are synchronized without regenerating old PDF extracts.
- [x] Unresolved YouClip mappings are preserved as unresolved rather than guessed.
- [x] The full 189-candidate page 14–17 ledger is not falsely marked complete.

## Failure classification

| Failure | Category (product / stale report / brittle test / fixture leak / environment / external service) | Evidence inspected | Corrective action | Re-run result |
|---|---|---|---|---|
| Front and luggage-compartment 12 V sockets share a general voltage label but are distinct features | semantic mapping risk | Existing `boot_12v_socket` definition and page 14 source statement | Register separate `front_12v_socket`; do not overload the boot socket attribute | Pending final CI |
| Cargo-cover applicability differs by seat count and trim | source-scope risk | Page 14 five-seat restriction; page 15 Expression optional-equipment list; pages 16–17 grade lists | Use standard/optional/not_available/unknown only where supported; keep seven-seat Extreme/Journey unknown | Pending final CI |
| Third-row statement applies only to seven-seat versions | applicability risk | Page 14 exact third-row statement and all 22 configuration codes | Import 11 seven-seat values and declare 11 five-seat configurations not_applicable | Pending final CI |

## Closure

- Final tested head SHA: pending.
- Required checks: Python 3.10; Python 3.13; Python 3.14; Package workflow / Windows; Generated documentation / documentation-baseline --check; Repository state / project-state --check.
- No PDF extraction or rendering was repeated.
- Merge only after all six required checks pass on the exact final head, branch is zero commits behind main and mergeability is clean.
