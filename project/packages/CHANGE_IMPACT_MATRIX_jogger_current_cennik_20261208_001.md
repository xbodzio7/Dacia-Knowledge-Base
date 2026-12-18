# Change-impact matrix — Jogger current MY26 cennik effective 2026-12-08

## Package identity

- Package: `jogger_current_cennik_20261208_reconciliation_20261218_001`
- PR: #1149
- Base SHA: `d87dd4516e35fbda56297af1482cb5c4fd56e76f`
- Candidate head SHA: refresh on final PR head
- Current source: `src_pl_jogger_price_my26_20261208`
- Archived PDF: `PDF/Cenniki/DACIA JOGGER cennik MY26 20261208.pdf`
- Official URL: https://cdn.group.renault.com/dac/pl/pdf/cenniki/jogger-price.pdf.asset.pdf/1796717679436.pdf
- Raw PDF SHA-256: `80ec9c34596011521d115ce32345615fdd19902fb3b0541c88e7f7fef48824da`
- Capture manifest: `data/source_intake/jogger_my26_20261208_capture.json`
- Effective date: 2026-12-08
- Changed pages vs 2026-11-02: 1 and 9. Pages 2–8 are text-identical and reused; no re-render or re-extraction.

## Change inventory

| Entity type | Exact paths | Added | Changed | Removed | Evidence / reason |
|---|---|---:|---:|---:|---|
| Availability observations | `data/master/configuration_attribute_availability.csv` | 151 | 0 | 0 | 113 current-source rows for the two new Expression automatic configurations; 38 existing-current rows reused from the 2026-11-02 source. Six status corrections are source-backed. |
| Scalar configuration values | `data/master/configuration_attribute_values.csv` | 54 | 0 | 0 | 52 technical scalar observations reused from the 2026-11-02 table plus two new seat-count values from page 1. |
| Technical ranges | `data/master/configuration_attribute_value_ranges.csv` | 18 | 0 | 0 | Existing verified 2026-11-02 dimension/technical ranges; no re-extraction. |
| Catalogue prices | `data/master/configuration_prices.csv` | 2 | 0 | 0 | Expression Eco-G 120 automatic 5-seat and 7-seat prices, effective 2026-12-08. |
| Configurations | `data/master/configurations.csv` | 2 | 0 | 0 | New active 5-seat and 7-seat Expression Eco-G 120 automatic configurations. |
| Canonical attribute | `data/master/attributes.csv` | 1 | 0 | 0 | ID 427, `third_row_opening_window`. |
| Source/configuration links | `data/master/source_configurations.csv` | 4 | 11 | 0 | 13 current source links total; 11 pre-existing links re-attributed to the 2026-12-08 edition, two new current-cennik links and two separate brochure links. |
| Commercial item/configuration mappings | `data/master/commercial_item_configurations.csv` | 16 | 0 | 0 | IDs 1038–1053: ten Expression automatic option mappings and six Extreme heated-seat WINTER-package-component mappings. |
| Source registration | `data/master/sources.csv`; `data/source_intake/jogger_my26_20261208_capture.json`; checksum sidecar | 1 | 0 | 0 | New active source record ID 133; raw PDF archived and SHA-256 verified. |
| Source/model and source/grade links | `data/master/source_models.csv`; `data/master/source_versions.csv` | 4 | 0 | 0 | One Jogger model link and three grade links. |
| Import spec and regression test | `data/imports/jogger_commercial_item_configurations_20261208.csv`; `tests/test_jogger_commercial_item_configurations_20261208.py` | 2 | 0 | 0 | Exact 16-row commercial mapping specification, source/configuration links and source hash verification. |
| Current completeness spec and test | `data/reporting/jogger_expression_ecog120_automatic_completeness.json`; `tests/test_jogger_expression_ecog120_automatic_reporting_scope.py` | 0 | 2 | 0 | Update current source identity and assert standard Expression equipment states. |
| Current cennik report and supporting summary | JSON/Markdown report; `project/sources/jogger-my26-20261208-official-pdf-web-snapshot.json` | 0 | 3 | 0 | Record source split, exact price/equipment findings, page reuse and explicit non-imports. |
| Project state and managed baseline docs | `project/state.json`, README, CHANGELOG, STATE_SUMMARY, SESSION_STATE, ROADMAP, SESSION_CONTINUITY | 0 | 7 | 0 | Baseline: 2,126 tests, 24,778 master rows, 9,193 scalar values, 490 ranges, 11,387 availability and 420 attributes. |

## Change-impact matrix

| Area | Required evidence | Result (PASS / FAIL / N/A) | Evidence (command: ... / artifact: ...) | Notes / unresolved items |
|---|---|---|---|---|
| Source identity | Archived PDF hash, source registry and effective date | PASS | artifact: data/source_intake/jogger_my26_20261208_capture.json | Observed: raw PDF SHA matches source registry and sidecar; pages 1 and 9 changed, pages 2–8 are identical to the 2026-11-02 edition. |
| Configuration inventory | Exact current catalogue rows and status | PASS | artifact: data/reporting/jogger_current_cennik_20261208_reconciliation_20261218_001.json | Observed: 13 priced current configurations; two new Expression Eco-G 120 automatic configurations are active. Historical TCe 110/Journey/Essential seven-seat remain excluded from current scope. |
| Prices | Exact source price/date for new configurations | PASS | artifact: data/master/configuration_prices.csv | Observed: 88,950 PLN (5-seat) and 93,450 PLN (7-seat), both effective 2026-12-08. The other 11 catalogue price cells are reused; no duplicate price rows. |
| Technical values and ranges | Source-to-master values, units and exact configuration applicability | PASS | artifact: data/master/configuration_attribute_values.csv | Observed: 52 technical scalar observations and 18 ranges reuse the archived 2026-11-02 source, whose page-5 WLTP table explicitly states that date; two seat-count values come from the new page-1 catalogue. |
| Equipment availability | Exact grade/configuration matrix and conservative unknown semantics | PASS | artifact: data/master/configuration_attribute_availability.csv | Observed: 151 cennik availability observations. Automatic climate control, electronic parking brake and Keyless Entry are standard for both new Expression configurations; the two air-conditioning rows are retained as printed. |
| Commercial options and packages | Exact current item/configuration status and amount | PASS | artifact: data/imports/jogger_commercial_item_configurations_20261208.csv | Observed: 16 new mappings. Ten cover the two Expression automatic configurations; six record heated front seats as a WINTER-package component on Extreme. Existing mappings for the other 11 current configurations are reused. Metallic-paint colour/price pairing remains unresolved and is not guessed. |
| New-configuration completeness | All declared technical/equipment slots reconcile | PASS | artifact: data/reporting/jogger_expression_ecog120_automatic_completeness.json | Observed: 57 technical slots and 60 equipment attributes per configuration; 113/114 technical and 119/120 equipment slots present; one not_applicable slot in each domain; zero missing. |
| Historical scope | Current and historical reports preserve correct configuration lifecycle | PASS | artifact: data/reporting/historical/jogger_tce110_manual_completeness.json | Observed: historical TCe/Journey/Essential-seven-seat data remains retained but excluded from current active catalogue completeness. |
| Generated documentation | State and managed baselines agree | PASS | artifact: project/state.json | Observed: 2,126 tests, 24,778 master rows, 9,193 values, 490 ranges, 11,387 availability and 420 attributes. |
| CI | Required checks on exact final head | N/A | artifact: project/SESSION_CONTINUITY.md | Final-head CI must pass all six required checks; current PR validation remains pending after the final data and historical-scope fixes. |

## Closure

- Current 2026-12-08 price matrix, current 13-configuration equipment/option coverage and 16 new commercial mappings are reconciled.
- Metallic paint's two-price pair is not assigned to named colours/configurations.
- Pages 7–8 contain accessory/winter-wheel content, not factory configuration availability.
- Pages 2–8 are reused from the prior identical capture; page-5 technical data remains dated 2026-11-02.
- No configurator inference is used.
- Final merge requires all six required checks to pass on the exact final PR head, branch current with main and clean mergeability.
