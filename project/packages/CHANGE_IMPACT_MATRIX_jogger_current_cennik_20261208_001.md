# Change-impact matrix — Jogger current MY26 cennik effective 2026-12-08

## Package identity

- Package: `jogger_current_cennik_20261208_reconciliation_20261218_001`
- PR: #1149
- Base SHA: `d87dd4516e35fbda56297af1482cb5c4fd56e76f`
- Candidate head SHA: refresh on final PR head
- Source: `src_pl_jogger_price_my26_20261102`
- Source PDF: `PDF/Cenniki/DACIA JOGGER cennik MY26 20261102.pdf`
- SHA-256: `94324e97d00e825ed537b525052dacfc436b57984880585e087852411b65a5da`
- Effective date: 2026-12-08
- Reviewed pages: 1, 2, 3 and 5; do not repeat page-5 extraction.

## Change inventory

| Entity type | Exact paths | Added | Changed | Removed | Evidence / reason |
|---|---|---:|---:|---:|---|
| Availability observations | `data/master/configuration_attribute_availability.csv` | 151 | 0 | 0 | Current cennik source rows; includes the 13 active configuration equipment matrix and the two new Expression automatic configurations. |
| Scalar technical values | `data/master/configuration_attribute_values.csv` | 54 | 0 | 0 | 52 technical scalar observations plus two exact seat-count values. |
| Technical ranges | `data/master/configuration_attribute_value_ranges.csv` | 18 | 0 | 0 | Source-stated technical ranges for the new Expression automatic configurations. |
| Catalogue prices | `data/master/configuration_prices.csv` | 2 | 0 | 0 | Expression Eco-G 120 automatic 5-seat and 7-seat prices, effective 2026-12-08. |
| Configurations | `data/master/configurations.csv` | 2 | 0 | 0 | New active 5-seat and 7-seat Expression Eco-G 120 automatic configurations. |
| Canonical attribute | `data/master/attributes.csv` | 1 | 0 | 0 | ID 427, `third_row_opening_window`. |
| Source/configuration links | `data/master/source_configurations.csv` | 4 | 0 | 0 | Exact current cennik and brochure source links for the two new configurations. |
| Current completeness spec and regression test | `data/reporting/jogger_expression_ecog120_automatic_completeness.json`; `tests/test_jogger_expression_ecog120_automatic_reporting_scope.py` | 2 | 0 | 0 | Explicit two-configuration current scope and full technical/equipment assertions. |
| Current cennik report | `data/reporting/jogger_current_cennik_20261208_reconciliation_20261218_001.json`; matching Markdown | 0 | 2 | 0 | Source page findings, added-record totals, complete new-configuration scope and residual page-2/3 option boundary. |
| Project state and managed baseline docs | `project/state.json`, README, CHANGELOG, STATE_SUMMARY, SESSION_STATE, ROADMAP, SESSION_CONTINUITY | 0 | 7 | 0 | Baseline: 2,125 tests, 24,757 master rows, 9,193 scalar values, 490 ranges, 11,387 availability and 420 attributes. |

## Change-impact matrix

| Area | Required evidence | Result (PASS / FAIL / N/A) | Evidence (command: ... / artifact: ...) | Notes / unresolved items |
|---|---|---|---|---|
| Source identity | Archived PDF hash, source registry and effective date | PASS | artifact: data/source_intake/jogger_my26_20261102_capture.json | Observed: source SHA matches the archived PDF; current source effective date is 2026-12-08. |
| Configuration inventory | Exact current catalogue rows and status | PASS | artifact: data/reporting/jogger_current_cennik_20261208_reconciliation_20261218_001.json | Observed: 13 priced configurations; two new Expression Eco-G 120 automatic configurations are active, historical TCe 110/Journey/Essential seven-seat remain inactive or excluded. |
| Prices | Exact source price/date for new configurations | PASS | artifact: data/master/configuration_prices.csv | Observed: 88,950 PLN (5-seat) and 93,450 PLN (7-seat), both effective 2026-12-08. The other 11 catalogue price cells are reused; no duplicate price rows. |
| Technical values and ranges | Source-to-master values, units and exact configuration applicability | PASS | artifact: data/master/configuration_attribute_values.csv | Observed: 54 scalar values and 18 ranges added. Existing page-5 technical table was reused; no rerender or re-extraction. |
| Equipment availability | Exact grade/configuration matrix and conservative unknown semantics | PASS | artifact: data/master/configuration_attribute_availability.csv | Observed: 151 current-cennik availability observations. Unknown states are retained as unknown; omissions are not converted to unavailable. |
| New-configuration completeness | All declared technical/equipment slots reconcile | PASS | artifact: data/reporting/jogger_expression_ecog120_automatic_completeness.json | Observed: 57 technical slots and 60 equipment attributes per configuration; 113/114 technical and 119/120 equipment slots present; one not_applicable slot in each domain; zero missing. |
| Commercial options and packages | Current source page-2/3 option cells and exact commercial mappings | N/A | artifact: data/reporting/jogger_current_cennik_20261208_reconciliation_20261218_001.json | Observed: remaining page-2/3 commercial-option candidate reconciliation is explicitly open; existing 2026-07/10 mappings are reused and no unverified new mapping is inferred. |
| Historical scope | Current and historical reports preserve correct configuration lifecycle | PASS | artifact: data/reporting/historical/jogger_tce110_manual_completeness.json | Observed: historical TCe/Journey/Essential-seven-seat data remains retained but excluded from current active catalogue completeness. |
| Generated documentation | State and managed baselines agree | PASS | artifact: project/state.json | Observed: 2,125 tests, 24,757 master rows, 9,193 values, 490 ranges, 11,387 availability and 420 attributes. |
| CI | Required checks on exact final head | N/A | artifact: project/SESSION_CONTINUITY.md | Final-head CI must pass all six required checks; current PR validation is pending after CSV and historical-scope fixes. |

## Closure

- Current cennik page-2/3 commercial-option reconciliation remains open; this report is not falsely marked complete.
- Page-5 technical table is closed and must not be re-extracted.
- No configurator inference is used.
- Final merge requires all six required checks to pass on the exact final PR head, branch current with main and clean mergeability.
