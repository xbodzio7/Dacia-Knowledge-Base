# Change-impact matrix — Jogger MY26 consolidated data assimilation

## Package identity

- Package: `jogger_my26_current_cennik_and_brochure_residual_assimilation_20261218_001`
- PR: #1149
- Base SHA: `d87dd4516e35fbda56297af1482cb5c4fd56e76f`
- Candidate head SHA: refresh on final PR head
- Current price-list source: `src_pl_jogger_price_my26_20261208`
- Current price-list PDF: `PDF/Cenniki/DACIA JOGGER cennik MY26 20261208.pdf`
- Current price-list SHA-256: `80ec9c34596011521d115ce32345615fdd19902fb3b0541c88e7f7fef48824da`
- Official price-list URL: https://cdn.group.renault.com/dac/pl/pdf/cenniki/jogger-price.pdf.asset.pdf/1796717679436.pdf
- Brochure source: `src_pl_jogger_brochure_20251217`; SHA-256 `eb4d44436c314d7e38d018af68e7475f03122a27f1e3f30e768f60432d338dd6`
- Scope: one consolidated Jogger data package covering current MY26 cennik reconciliation, brochure residual imports from already-reviewed pages, and reporting lifecycle compatibility. Existing source captures and page analyses are reused; no PDF pages are re-rendered or re-extracted.

## Consolidated change inventory

| Entity type | Exact paths | Added / changed | Evidence / reason |
|---|---|---:|---|
| Current catalogue | `data/master/configurations.csv`, `configuration_prices.csv`, `source_configurations.csv`, `source_versions.csv`, `source_models.csv` | 2 new current configurations; 2 catalogue prices; source relationships reconciled | Two new Expression Eco-G 120 automatic variants, five- and seven-seat, priced at 88,950 PLN and 93,450 PLN effective 2026-12-08. Historical variants remain retained with lifecycle status reflecting the current catalogue. |
| Equipment availability | `data/master/configuration_attribute_availability.csv` | 289 rows added; six status corrections within the batch | Current cennik equipment and commercial matrix plus brochure-derived cargo cover, front 12 V socket, spare-wheel/roof-rail and wireless-charging observations. Unknown states remain unknown; no unsupported unavailable inference. |
| Technical values and ranges | `data/master/configuration_attribute_values.csv`, `configuration_attribute_value_ranges.csv` | 106 scalar values; 18 ranges | Exact Jogger technical observations, including third-row folding for seven-seat variants; existing source evidence is reused where applicable. |
| Canonical attribute | `data/master/attributes.csv` | 2 attributes | `third_row_opening_window` and `front_12v_socket`; front cabin socket is kept distinct from luggage-compartment socket. |
| Commercial options | `data/master/commercial_item_configurations.csv`, `data/imports/jogger_commercial_item_configurations_20261208.csv` | 16 net-new mappings | Ten Expression automatic option mappings and six Extreme heated-seat WINTER-package-component mappings. Unresolved metallic-paint colour/price pairing is not guessed. |
| Source archive | `data/master/sources.csv`, `data/source_intake/jogger_my26_20261208_capture.json`, checksum sidecar and archived PDF | 1 current source registration plus verified capture | Official nine-page cennik archived and SHA-256 verified. Pages 1 and 9 changed versus 2026-11-02; pages 2–8 were text-identical and reused. |
| Brochure imports | `data/imports/brochure_technical_values/jogger-page14-17-residual-20251217.json`, `jogger-wireless-charging-20251217.json`, matching importers and tests | 132 source-backed availability rows and 11 technical values | 110 availability rows for cargo cover, front 12 V socket, spare wheel and roof-rail attributes; 22 wireless-charging states (14 standard, 8 unknown); 11 seven-seat third-row folding values. |
| Completeness/reporting scopes | Current and historical Jogger completeness/evidence specs and reporting tests | Scope and lifecycle reconciliation | Current active scopes remain limited to current configurations. Historical scopes retain finite, explicit configuration membership and use the `any` status sentinel where necessary; no automatic enrolment. |
| Reports and evidence | `data/reporting/jogger_current_cennik_20261208_reconciliation_20261218_001.*`, `jogger_brochure_pages14_18_22_23_reconciliation_20261218_001.*` | Current cennik and brochure reconciliation reports updated | Preserve page-level provenance, source cutoffs, non-import decisions, unresolved YouClip mappings and the 189-candidate residual boundary. |
| Reporting tooling | `tools/reporting/configuration_scope.py`, `configuration_scope_runtime.py`, `configuration_comparison_bundle.py` | Historical/current scope compatibility and active inventory fixes | Historical selections remain explicit; current comparison inventory is checked only against active current scopes. |
| State and generated documentation | `project/state.json`, `project/STATE_SUMMARY.md`, README, CHANGELOG, ROADMAP, SESSION_STATE and SESSION_CONTINUITY | Synchronized | Master CSV baseline: 49 files, 24,780 rows; 9,193 scalar values; 490 ranges; 11,387 availability rows; 420 attributes; availability states: 9,107 standard, 744 optional, 1,433 not_available, 82 package and 21 unknown. |

## Change-impact matrix

| Area | Required evidence | Result | Evidence | Notes / unresolved items |
|---|---|---|---|---|
| Current source identity | Archived cennik hash, source registry, effective date | PASS | `data/source_intake/jogger_my26_20261208_capture.json` | Exact raw PDF identity and source date verified. |
| Current catalogue | Exact current configuration rows and prices | PASS | `data/reporting/jogger_current_cennik_20261208_reconciliation_20261218_001.json` | 13 priced current configurations represented by the cennik package; two new Expression automatic variants added. |
| Technical values | Source-to-master values, units and applicability | PASS | `data/master/configuration_attribute_values.csv` | Values dated to the source edition actually carrying the technical table; page-5 data retains its printed 2026-11-02 date. |
| Equipment availability | Exact grade/configuration matrix and conservative unknown semantics | PASS | `data/master/configuration_attribute_availability.csv` | All 289 new/corrected rows have source evidence; unknown is not converted into unavailable. |
| Commercial mappings | Exact current item/configuration status and prices | PASS | `data/imports/jogger_commercial_item_configurations_20261208.csv` | 16 net-new mappings; metallic paint pairing remains unresolved. |
| Brochure residual facts | Page/section/trim evidence and exact applicability | PASS | `data/imports/brochure_technical_values/jogger-page14-17-residual-20251217.json` | Third-row folding applies only to seven-seat variants; five-seat rows are explicitly not applicable. YouClip mounting-point count and phone-holder equivalence remain unresolved. |
| Wireless charging | Standard versus unknown per exact trim | PASS | `data/imports/brochure_technical_values/jogger-wireless-charging-20251217.json` | 14 standard and 8 unknown; no unavailable inference. |
| Historical scope | Historical membership survives current lifecycle changes | PASS | `data/reporting/historical/jogger_ecog120_automatic_completeness.json` | Explicit historical membership remains separate from the current active catalogue. |
| Current comparison inventory | One-to-one mapping of all current active configurations | PASS | `tools/reporting/configuration_comparison_bundle.py` | Historical scopes do not contaminate the current active mapping. |
| Generated documentation | Canonical state and managed baseline agree | PASS | `project/state.json` | Counters reflect the current PR branch, not the pre-import baseline. |
| CI | Required checks on exact final head | PENDING | GitHub checks for PR #1149 | Merge only after all six required checks pass on the exact final head and branch remains current with main. |

## Test and evidence contract

- Current and historical configuration scopes are explicit; historical scopes never auto-enrol current configurations.
- Exact source-backed rows are checked for unique IDs, unique identities, status distributions and idempotent imports.
- The front cabin 12 V socket is not conflated with the luggage-compartment socket.
- Third-row folding is not projected onto five-seat configurations.
- Cargo-cover, roof-rail and wireless-charging unknowns remain unknown unless the source directly states a value.
- Metallic-paint colour/price pairing and YouClip mounting-point/phone-holder semantics remain unresolved rather than inferred.
- Existing PDF page captures and render receipts are reused. No already-processed page is re-rendered or re-extracted.
- The 189-candidate residual ledger is not marked complete merely because the current import batch is closed.

## Failure classification

| Failure | Category (product / stale report / brittle test / fixture leak / environment / external service) | Evidence inspected | Corrective action | Re-run result |
|---|---|---|---|---|
| Active Jogger configurations had availability observations linked to the superseded 2026-11-02 source code, while the current source relationship is 2026-12-08. | product / provenance integrity | `data/master/configuration_attribute_availability.csv`; `data/master/source_configurations.csv`; current cennik page comparison recorded above | Repointed 38 unchanged-page observations for active configurations to the current 2026-12-08 source identity and updated their observation dates/record IDs; historical-only configurations were left unchanged. | Pending full Quality and comparison workflow results on the updated head. |
| Project evidence manifest retained paths to three retired, consolidated change-impact matrices. | stale report / repository state | `project/state.json`; candidate-tree package directory | Removed only the three obsolete paths; retained the consolidated matrix and still-existing evidence paths. | Project state and package preflight PASS on the updated head. |
| Quality rejected the consolidated matrix because the required failure-classification section was absent. | brittle test / documentation contract | Quality workflow log for the exact prior head | Added this section and recorded the two inspected failures and corrective actions. | Pending Quality rerun on the updated head. |

## Closure

- Final tested head SHA: pending.
- Required checks: Python 3.10; Python 3.13; Python 3.14; Package workflow / Windows; Generated documentation / documentation-baseline --check; Repository state / project-state --check.
- No PDF extraction or rendering was repeated.
- Merge only after all six required checks pass on the exact final head, branch is zero commits behind main and mergeability is clean.
