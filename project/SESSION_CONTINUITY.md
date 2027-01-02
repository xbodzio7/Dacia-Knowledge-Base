# DKB session continuity — 2026-12-29

## Canonical state
- Repository: xbodzio7/Dacia-Knowledge-Base, GitHub-first.
- `project/state.json` is the canonical task and scope record.
- PR #1328 has merged successfully as `3b3715df0a7eab2e750fd02664e0c968df059ad9`; all six required checks passed on its exact head.
- Retained historical continuity anchor: workflow run `48153554705`.
- Retained historical commit anchor: `c82ea20af6236c4fa34b5fd1ca2c07b3f6b6bb93`.

## Latest verified checkpoint
- PR #1328 merged as `3b3715df0a7eab2e750fd02664e0c968df059ad9`; all six required checks passed on its exact head.
- The final owner decision and remaining closure scope are recorded immediately below.

## Final owner decision — 2026-12-29
The project owner explicitly stopped all further data additions:
- No new master-data records.
- No new source-data additions or evidence assimilation.
- No new imports or write-back operations.
- Use only data and analyses already present in the repository.

The only remaining work is:
1. Finish the existing buyer-facing comparator using existing data.
2. Publish it for browser use and verify the public site.
3. Produce a stable, validated release.

Groups D, R and C remain out of scope except for the minimum publication work:
- D: infrastructure/automation expansion.
- R: additional reports and report polish.
- C: repository cleanup and unrelated maintenance.

## Existing comparator and dual-interface publication checkpoint
- Current Claude buyer page: `docs/index.html`; generator: `tools/offer_page.py`; template: `tools/offer_page_template.html`.
- PR #1331 merged as `044673c888abac24fa51b7e701c88da460c13e9b`: existing-data source-date ranges and explicit data-gap explanations were added; no records were added.
- PR #1332 merged as `dd70a356a2ba6109a7a43fd65ca8968227183da6`; GitHub Pages deployment workflow is enabled.
- Pages run `52419462657`, attempt 2, completed successfully. Intended URL: https://xbodzio7.github.io/Dacia-Knowledge-Base/. Public browser rendering still needs independent verification.
- Historical ChatGPT UI recovered from the existing repository implementation present in release snapshot `data-products-v1.21.0` (commit `1603423a86f2e4168f1d2bca14a795bc4de63b9b`): `tools/reporting/configuration_shortlist_html.py`, `tools/reporting/configuration_shortlist_selection_html.py`, `tools/reporting/configuration_shortlist_equipment_groups.js` and `.css`, plus the existing shortlist/configurator scripts.
- Its preserved features include the task-first entry (configure, compare, browse, sources), eight configurator steps, model/version/powertrain/fuel/price/seats/equipment filters, configuration cards, multi-configuration comparison, differences-only view, and source-bounded observations. The task-first entry was added in PR #622.
- The Claude page currently represents 82 current-offer configurations across seven model labels. The historical ChatGPT shortlist is generated from active master configurations and may intentionally expose a broader scope; do not silently rewrite its historical filtering semantics to force identical counts. Both variants must use only the same current repository master data and must not add records.
- Intended delivery: one published page with a visible Claude/ChatGPT switch. The Claude page remains the default; the ChatGPT variant is generated as `docs/chatgpt.html` by the Pages workflow from existing master data.

## Execution guardrails
- GitHub-first; no local repository sync, terminal/Git Bash, Work, Codex or TinyFish.
- Preserve main branch protection and all six required checks.
- Do not repeat completed PDF extraction, OCR, rendering or comparisons.
- Do not invent dates, values, source status or publication success.
- Merge only after all six required checks pass on the exact PR head.

## Next action
Publish the recovered ChatGPT shortlist alongside the existing Claude comparator with a visible interface switch, verify both variants in a browser, then complete the stable release. No new data or imports.


## Restored comparator interface corrections — 2026-12-29
- The owner asked to recover and apply the previously requested interface corrections. The current scoped work is the fuel-first selector with engine options filtered from canonical configuration compatibility, plus the missing Striker model thumbnail.
- Implemented on branch `finish-comparator-interface-fixes-20261229`:
  - Fuel selector now precedes the engine selector in the shortlist form.
  - Engine choices are derived from existing configuration records and constrained by selected model, grade/version and fuel. Incompatible engine selections are cleared when the available choices refresh; reset and initial filter restoration use the same path.
  - Registered the official Dacia Polska Striker grade packshot URL from the official Striker page. The shortlist renderer shows that image when available and retains a deterministic inline SVG fallback for offline/error cases; the historical v1.2 picker already supports official image URLs with a fallback.
  - Added regression assertions for fuel-to-engine compatibility, thumbnail fallback and selector order.
- No master-data rows, imports, or new data observations were added. The Striker image is an interface asset/source reference only.
- Validation and deployment are pending the PR checks; do not mark the roadmap items complete until all six required checks pass and the deployed browser output is verified.
- Continue this same task; do not restart data work or create a new data-product release/tag.


## Canonical comparison-row correction — 2026-12-29
- Owner reported that wheel material values such as “stalowe” appeared under different comparison rows depending on model, and suspected mixed Polish/English attribute naming.
- Existing evidence confirms that legacy imports placed material-only values under wheel_finish (including stalowe and aluminiowe), while wheel_material already exists. The reviewed data/master/attribute_aliases.csv also contains five high-confidence legacy attribute-code aliases.
- PR #1337 (fix-canonical-comparison-attribute-rows-20261229) adds a non-destructive display projection in tools/reporting/configuration_shortlist_html.py: reviewed attribute-code aliases resolve to canonical comparison keys; exact material values stored historically under wheel_finish resolve to wheel_material; actual finishes (black, bi-tone, diamond-cut) remain separate.
- The projection retains source attribute code, raw value, source code and observation date; where canonical and legacy observations collide, the catalog keeps the source observations and presents one comparison row. No master rows, sources or imports are changed.
- Regression tests cover Polish/English material variants, actual finish separation, reviewed aliases and preservation of original source identity.
- PR checks, deployed browser verification and merge are pending. Do not mark the task complete until the exact PR head passes all six required checks, deployment is successful, and the published comparison output is inspected.

- Follow-up visual consistency correction: the Striker source record previously used the smaller `grade_carrousel_thumb_1_small` image endpoint, unlike the other families' shared large car-picker packshot variant. PR #1337 now switches only the Striker `image_url` to the same official `ONE_DACIA_PP_XLARGE_DENSITY1/d_brandSite_carPicker_1.png` endpoint pattern. Opera opened the exact new URL successfully; it returned a 489×326 image. A regression test asserts Striker, Duster and Bigster use the same packshot variant. This change standardizes source image framing rather than changing the thumbnail component or scaling rules.


## PR #1337 merged — comparator publication verified — 2026-12-29
- PR #1337 merged to `main` as `09af4518744fb43561452b3801bf3a3c76e041bc`; exact PR head was `e952e53e8c6e270ed69504c23b22ff7955ae9b2b`.
- All six required checks passed on that exact PR head: Python 3.10, Python 3.13, Python 3.14, Package workflow / Windows, Generated documentation / documentation-baseline --check, and Repository state / project-state --check.
- GitHub Pages workflow `Publish buyer comparator` run `52613831226` completed successfully. The public Claude page and ChatGPT shortlist both loaded in Opera:
  - https://xbodzio7.github.io/Dacia-Knowledge-Base/
  - https://xbodzio7.github.io/Dacia-Knowledge-Base/chatgpt.html
- The published ChatGPT shortlist accessibility tree contains Striker in the model selector and Striker configuration cards. Its image URL uses the same official `ONE_DACIA_PP_XLARGE_DENSITY1/d_brandSite_carPicker_1.png` packshot endpoint pattern as the other model families; the old `grade_carrousel_thumb_1_small` endpoint is absent.
- Canonical wheel-material mapping and source-provenance behavior passed the exact-head regression suite. The live comparison-table interaction was not click-tested: the available Opera connector has no click action, so do not claim interactive verification.
- No master data, source data or imports were added. The post-merge DKB Autonomous Engine workflow failed its unrelated dispatch-missing-required-PR-validation job; this was not a required PR check and did not block the successful Pages deployment. Do not expand scope to repair it under the owner's final-closure-only instruction.
- No stable release tag was created. Obtain explicit owner approval before creating one.

## Owner-requested comparator correction follow-up — 2026-12-30
- The owner clarified that the seat filter must support multiple selected values simultaneously, with both exact-value OR matching and a separate “at least” mode. The browser filter now accepts a list of seat counts; the UI presents a multi-select and a condition selector. Selecting 5 and 7 in exact mode returns 5-seat OR 7-seat configurations; minimum mode uses the smallest selected count as the lower bound.
- The owner requires canonical Polish parameter names in the master registry, not merely translated display labels, and one unique Polish label per distinct parameter.
- Added Polish labels for all 139 attribute codes currently used by scalar comparison observations and aligned corresponding master attribute names. Duplicate active Polish labels were disambiguated. All 422 master attribute names are currently unique.
- The previous exact duplicate master names were gear_count / number_of_gears, offroad_approach_angle / approach_angle, and offroad_departure_angle / departure_angle. The first pair already had a reviewed alias; the two angle aliases are now registered as read_legacy_only and resolve to the canonical off-road angle attributes.
- Added distinct Polish labels and master names for maximum_kerb_weight, turning_circle_between_kerbs, and turning_circle_wheel_track. The measurement-basis variants remain distinct because they are not proven equivalent.
- Comparison labels for elasticity_80_120 now include the fuel and selected gear, e.g. LPG — 4. bieg, so separate measurements no longer look like duplicate rows.
- Existing-data inspection: injection_type observations are present for Jogger petrol/LPG configurations and Sandero Stepway configurations. The regular Sandero III configurations currently have no injection_type rows in configuration_attribute_values.csv; do not infer them from Stepway or another engine. A regression test now checks that Jogger injection values reach the browser comparison catalog.
- Cargo capacity observations include different units and cargo-loading contexts. Keep VDA/ISO, luggage-cover, seat-back and folded-seat measures distinct; merge only verified equivalent identities.
- Regression tests added for multi-value and minimum seat filtering, Jogger injection-value visibility, gear-qualified comparison labels, new aliases, unique master names and unique Polish labels.
- Work is in progress on branch fix-comparator-parameter-identity-polish-seats-20261229. No new technical observations, sources or imports have been added. Do not mark the correction package complete until the full required PR checks pass and the public comparator is verified.
- Additional filter check: the existing Striker Mild Hybrid-G 140 LPG/benzyna configurations use the canonical fuel code lpg_petrol. The current browser filter compares this code directly; a regression test now verifies that selecting LPG / benzyna retains the existing Mild Hybrid-G configurations.
- Cargo context display was also audited: measurement basis ordinary_litre and compartment values main_luggage_compartment / source_stated_total were falling back to raw English code text. Added explicit Polish labels (litry, główna przestrzeń bagażowa, łączna pojemność podana przez producenta) and a regression test distinguishing litre and VDA/ISO contexts.
- CI note: an automated repository workflow refreshed the verified PDF candidate-coverage documentation on this branch after the comparator changes. This is documentation-only; it does not add vehicle observations, imports or source evidence.

## PR #1341 — CI remediation checkpoint — 2026-12-30
- Latest remediation work remains on `fix-comparator-parameter-identity-polish-seats-20261229`; do not restart the comparator task or select another package.
- Quality run `52648148874` identified two direct stale-contract failures: the Sandero valve-count test still expected English names for `cylinder_count` and `total_valve_count`, and the accepted brochure chassis measurement model receipt retained four English names that no longer matched `data/master/attributes.csv`. The remaining chassis-review test failures were downstream consequences of the report/catalogue mismatch.
- Updated the valve-count regression expectations to the canonical Polish names, aligned all four names in `data/reporting/brochure_chassis_measurement_context_model.json`, and added the Polish `valves_per_cylinder` name to the master and comparator label registry. No observations, IDs, values or source mappings were changed.
- Added `project/packages/CHANGE_IMPACT_MATRIX_Buyer_Comparator_Interface_Corrections_and_Final_Publication.md` to satisfy the existing Python 3.14 source/master-data change-impact gate. Its matrix uses the required five columns and references existing repository evidence, including `.github/workflows/quality.yml`.
- Updated `project/state.json` without changing the active package or its status. The comparator follow-up remains `in_progress`.
- Current CI must be checked again against the exact latest PR head after this documentation commit. Do not rely on runs from earlier SHAs. Required checks remain unchanged: Python 3.10, Python 3.13, Python 3.14, Package workflow / Windows, Generated documentation / documentation-baseline --check, and Repository state / project-state --check.
- Auto-merge remains enabled. Do not create a release tag. After all six checks pass on the final head, verify merge and Pages deployment, then inspect the public comparator in Opera. The available Opera connector supports navigation and reading but not click interaction; do not claim click-tested filters.

- Follow-up Python 3.14 contract finding: `tools/check_shared_master_test_contracts.py` flagged the Sandero availability regression because it used a broad exclusion filter rather than the package's exact configuration set. The test now scopes the same 423 dated availability rows to the seven exact Sandero/Sandero Stepway configurations in `EXPECTED_MAPPING`; the values and observations are unchanged. This is a test-scope correction, not a data change.

- The Python 3.14 report-impact gate also identified the six-family current cennik reconciliation report as transitively affected by the master attribute registry change. To avoid silently presenting stale analysis as current and without expanding this comparator task into report regeneration, its existing JSON and Markdown were both marked `needs_review` with an explicit freshness deferral. Original analysis, source evidence and input fingerprints are preserved; re-evaluation is required before restoring `current`.
- The package change-impact matrix now records this report deferral. No new report or source evidence was created.


- Follow-up Python 3.13/3.14 finding on 2026-12-30: the remaining `report/catalogue mismatch: payload.name` came from the accepted chassis measurement model receipt retaining the English label `Payload`, while the canonical master attribute is `Ładowność`. Updated only the existing receipt's `new_attributes` label to `Ładowność`; its attribute code, ID, type, unit, description, source evidence and all observations remain unchanged. The existing verifier continues to compare the complete receipt/catalogue contract, so this is a data-alignment fix rather than weakening the validation. Recorded the correction in `project/state.json`. New commit at the time of this note: `f1745b9c31b8fae3de28cc047294fde7ec02392d`; rerun and inspect all six required checks on the latest exact PR head.

- CI follow-up on 2026-12-30: the prior receipt-only correction did not resolve the contract because `data/master/attributes.csv` still had the English master label `Payload` for `payload` (ID 392). The canonical Polish label is `Ładowność`, matching the already-corrected existing chassis model receipt. Updated only that one `name` field in the master catalogue; preserved code, ID, category, type, unit, description, status and all observations. The verifier remains unchanged. Commit: `99fbfc57465776bf80c36fc8960a48ff1d487986`. Re-run all six required checks on this latest head; earlier failures belong to the previous head.

## Comparator correction and publication checkpoint — 2026-12-30

- PR #1341 (`fix-comparator-parameter-identity-polish-seats-20261229`) was merged automatically after all six required checks passed on exact head `89c06fe0dec2185c01c78dddf94d7a62b9b0dec5`: Python 3.10, Python 3.13, Python 3.14, Package workflow / Windows, Generated documentation / documentation-baseline --check, and Repository state / project-state --check.
- Merge commit and current `main` at verification: `c1fb3b4b6574637aff0815e3fc148a155caa4626`.
- The `Publish buyer comparator` workflow completed successfully on that main commit (run `52726053179`, deploy job `163183525854`, conclusion `success`).
- Public browser verification remains outstanding. Opera Browser Connector timed out twice on `list_tabs` and once on direct navigation to the published site; this is a connector availability blocker, not evidence of a site failure. Retry Opera verification of `https://xbodzio7.github.io/Dacia-Knowledge-Base/` and `/chatgpt.html` when the connector responds. Do not claim visual or interactive checks that were not performed.
- Do not create a release tag without explicit owner approval. No new master observations, sources or imports were added as part of this comparator correction.


## Final public UI inspection and localized drivetrain labels — 2026-12-30

- Opera Browser Connector recovered. The public `/chatgpt.html` page loaded and its accessibility tree was readable. It exposed the expected multiple-seat selector with exact/minimum modes and the `LPG / benzyna` fuel option.
- The same live inspection found a remaining in-scope presentation defect: transmission filter options were rendered as English `automatic` / `manual`; powertrain filter and configuration labels included English phrases such as `mild hybrid-G 140 auto 4x2`. This was a real UI issue, not a source-data defect.
- Started focused branch `fix-comparator-polish-powertrain-facets-20261230` from main `8cba56c53c264b49e61d5a68a65b629161e4cd60`. Added presentation-only Polish labels in `tools/reporting/configuration_shortlist_html.py` and `tools/reporting/configuration_shortlist_browser.js`, retaining original raw transmission and powertrain codes for filtering and matching. Added regression tests in `tests/test_configuration_shortlist_html.py`.
- Intended display mapping includes `automatic → automatyczna`, `manual → manualna`, `mild hybrid-G → miękka hybryda-G`, `hybrid → pełna hybryda`, `hybrid-G → hybryda-G`, `electric → napęd elektryczny`; Dacia engine designations such as `Eco-G` and `TCe` remain unchanged. Redundant English `auto` is omitted from the powertrain display because transmission is shown separately.
- No master data, observations, source evidence, imports or reports changed. The new branch requires the six existing required checks, protected-main merge and a fresh successful comparator deployment before final public inspection.
- Opera's accessibility tree can inspect rendered content but the connector does not expose a click action; do not claim live filter interactions were click-tested. Do not create a release tag without explicit owner approval.

## Comparator UX correction — 2026-12-30 (PR #1346)
- Owner asked why the shortlist exposes a separate seat-condition selector when the seat filter already supports multiple checked values, and reported repeated comparison sections (notably Wheels and Multimedia). The wheel comparison must retain separate material, type/finish and design attributes.
- PR #1346 (fix-comparator-seats-and-duplicate-sections-20261230) removes the redundant visible seat-condition selector. Multiple checked seat values now express OR matching. The underlying minimum-seat API contract is retained for compatibility but is no longer exposed as a second UI control.
- The multi-configuration comparison now sorts all rows by category before rendering, keeping each category contiguous and therefore emitting one section heading per category even when rows originate from both technical observations and equipment facets.
- Existing wheel attributes remain distinct: wheel_material, wheel_finish, and wheel_design; their labels are respectively material, finish/type and design. No source/master observations, imports or reports were changed.
- No new test method was added; regression assertions were folded into the existing test baseline to preserve the established count.
- PR checks and deployment verification are pending. Do not mark the correction complete until all six required checks pass on the exact final PR head, the merge is confirmed, the comparator deployment succeeds, and the published comparison is inspected. Preserve exact cennik naming (including Electric 70 and Electric 100).


## Owner-requested duplicate-parameter correction — PR #1348 — 2026-12-30
- PR #1347 was closed unmerged as superseded; its documentation-only closure claim was not merged. The comparator correction is tracked in PR #1348.
- PR #1348 (`fix-comparator-duplicate-parameter-values-20261230`) changes only the existing comparison projection, its selection logic and regression tests. No source observations, master records, source files, imports or reports are added or deleted.
- The projection combines scalar values and equipment availability under one attribute row. A standard/optional/not-available state is no longer substituted as a variant/material/design value; boolean availability may display `tak`/`nie` when no scalar value exists.
- Canonical values are selected by source class (Polish cennik, official brochure, configurator) and newest date within that class. Existing source observations and source provenance remain retained; conflicting values are not joined with a slash.
- Existing wheel-material and spare-wheel repair-kit labels are projected to Polish terminology. Wheel material, finish and design remain distinct unless a source-visible value proves the same identity.
- Regression coverage includes one-row scalar/availability projection, no duplicate upholstery row, boolean availability fallback, wheel value normalization and spare-wheel label normalization.
- An earlier implementation checkpoint (`f2dd9e20faf65f8f8e7745176280e4c2dcbf37f7`) passed all six required checks, but subsequent regression-hardening commits superseded that SHA. Those earlier results are not final validation for the current branch head.
- Next: final code/data audit, protected-main merge after exact-head checks, successful Publish buyer comparator workflow, and Opera inspection of the deployed `/chatgpt.html`. The available Opera connector has no click action; do not claim click-testing.
- No stable release tag is created without explicit owner approval.

- Follow-up hardening after the earlier passing checkpoint: comparison availability facets now carry the canonical attribute data type. Status-only rows for non-boolean properties (including wheel material) display an explicit missing-value state instead of "seryjnie"; boolean availability remains mapped to "tak"/"nie". Regression coverage checks all four non-boolean availability states and status-only material rows.
- Wheel-design normalization now removes only a recognized material prefix and preserves the complete remaining source descriptor, including size and finish qualifiers; the regression assertion covers "TERGAN 215 diamentowane" rather than truncating it to "TERGAN".
- Extended regression coverage to assert unique comparison row labels and the source hierarchy (Polish cennik before brochure before configurator, newest cennik within its class).
- Repository-wide active attribute-name audit on the current correction branch: 422 active attributes, zero exact duplicate active names, and seven reviewed legacy alias codes. No master data or source observations were modified.
- `project/state.json` and this continuity record now describe PR #1348 as the active correction. All checks must be read again for the latest branch SHA; no earlier green result is transferable to a later commit.

- Added a full production-catalog regression in the existing shortlist test: it builds comparison rows across every active configuration and asserts that displayed parameter labels are unique and that upholstery, wheel material, wheel design and spare-wheel properties never receive availability-state values. This supplements the small fixture tests; final CI must validate this complete-catalog audit.
- Closed stale PR #1338 without merging: it extended changes into the separate comparison HTML/workbook reporting paths, outside the accepted buyer-comparator-only closure scope; the relevant canonical aliases are already in main and the active buyer-comparator correction remains in PR #1348.
- Wheel-material/finish source audit found 17 existing `wheel_finish` observations, all paired with a separate same-configuration `wheel_material` observation. Corrected the projection so compound finish values such as `czarne aluminiowe`, `black alloy` and `ciemne stalowe` become finish-only values (`czarne` / `ciemne`), while material remains sourced from the distinct material observation. Added regression assertions and included the finish row in the production-catalog invalid-status audit; no observations were rewritten or created.
- Expanded the production-catalog regression from the named wheel/upholstery examples to every non-boolean attribute type discovered in catalog facets. The full active configuration set now fails validation if any non-boolean property row receives an availability status, regardless of its parameter name.


## PR #1348 merged — comparator correction published and inspected — 2026-12-30

- PR #1348 (`fix-comparator-duplicate-parameter-values-20261230`) merged to `main` as `af4ae4bfaff04b77bd5cb40f4e177557a54fd21b`; exact PR head: `d6bdc1ecfe4aeeeed98476e02fcf9ec2c7032329`.
- All six required checks passed on that exact PR head: Python 3.10, Python 3.13, Python 3.14, Package workflow / Windows, Generated documentation / documentation-baseline --check, and Repository state / project-state --check.
- Post-merge Quality run `52841200916` and Repository Baselines run `52841200945` both passed.
- GitHub Pages workflow `Publish buyer comparator` run `52841201026`, deploy job `163575029197`, completed successfully.
- Opera loaded the deployed public ChatGPT comparator after navigation to the cache-busted URL containing the exact merge SHA: `https://xbodzio7.github.io/Dacia-Knowledge-Base/chatgpt.html?verify=af4ae4bfaff04b77bd5cb40f4e177557a54fd21b&reload=1`. The page title, main UI, filters and configuration catalogue rendered; the accessibility tree was readable. The fresh page had no configurations selected for comparison, so no comparison rows were visible in that browser state. The connector has no click action; do not claim a click-tested comparison interaction.
- Pre-fix public comparison snapshot contained 10 duplicated parameter labels (10 redundant extra rows): Fabryczne ograniczenie prędkości, Filtr cząstek stałych, Język interfejsu według źródła, Liczba świateł cofania, Materiał obręczy kół, Rodzaj dachu według źródła, Rodzaj koła zapasowego, Tryb jazdy ECO, Wariant tapicerki and Wzór obręczy kół. Those duplicate rows contained 20 availability-status values misrepresented as property values: 18 `seryjne`, one `opcjonalne` and one `niedostępne`.
- The production-catalog regression builds comparison rows across every active configuration and now asserts unique displayed parameter labels plus zero availability-status values in every non-boolean property row. It passed on the exact merged PR head.
- The active attribute registry audit found 422 active attributes with zero exact duplicate active names; seven reviewed legacy alias codes canonicalize known legacy identities. All 17 existing wheel-finish observations have a separate same-configuration material observation. Wheel material, finish and design remain distinct; compound finish descriptors are projected to the explicit finish term while material remains source-backed.
- Source authority is current Polish cennik first, official brochure second, configurator third, newest within a source class. The relevant upholstery/wheel/spare-wheel observations include current Polish cennik records; existing configurator observations remain fallback where the applicable cennik has no configuration-specific value. No brochure observation was required to resolve the named conflicts. No master data, source observations, sources, imports or reports were added, deleted or rewritten.
- No conflict requiring manual owner resolution surfaced in this correction pass. Missing scalar values remain explicitly missing rather than inferred.
- PR #1338 and PR #1347 were closed without merge; #1338 expanded into separate comparison HTML/workbook reporting outside the accepted buyer-comparator-only scope, while #1347 contained an obsolete documentation-only closure claim.
- The correction package is complete. The only remaining planned closure step is a stable release candidate and exact-commit validation, which must not begin until the owner explicitly approves creation of a stable release tag. No tag has been created.


## Owner-approved Striker heated windscreen / washer-nozzle split — 2026-12-31
- The owner explicitly approved separating the combined Striker MY26 page-5 line. PR #1354 (`fix-striker-heated-windscreen-nozzle-split-20261231`) is the scoped implementation; validation is pending.
- The original cennik label and the 1,000 PLN Journey optional price remain attached to the combined source line; no price is allocated between components.
- For Expression/Extreme, the heated front windscreen is represented as part of the existing Pakiet Zimowy Plus item using existing attribute `heated_windscreen`, because the printed package composition lists it.
- Heated washer nozzles are represented separately as `unknown` for all seven Expression/Extreme configurations. The package composition does not list the nozzles; do not infer their availability from marker P.
- Essential remains `not_available` per the printed dash. No new source, technical attribute, configuration observation, analytical report or release asset is added.
- PR #1354 initially failed the mandatory change-impact-matrix gate; the required single package-specific matrix is now included. Preserve all six required checks and merge only after they pass on the exact final head.
- After merge, verify the published comparator in Opera; do not claim click-testing. Stable release tagging remains blocked on explicit owner approval.


## Owner-approved one-off configurator residual closure — 2027-01-01

- The owner gave a newer, narrowly scoped instruction to re-check the remaining missing parameter cells and write back only exact source-confirmed facts for the existing Sandero Stepway Extreme Eco-G 120 manual and Jogger Extreme Eco-G 120 manual 5/7-seat configurations. This is a one-off exception; it does not reopen general data assimilation.
- Reused the retained exact-configuration page text in `project/sources/dacia-pl-configurator-native-pdf-page-ledger-20260809.json`; no PDF was re-rendered or re-extracted.
- Added 8 scalar values: `centre_console_variant` for Stepway and both Jogger seat counts; `steering_wheel_material=eco_leather` for both Jogger seat counts; and `particulate_filter=true` for Stepway and both Jogger seat counts.
- Added 10 Jogger availability records, five per seat-count configuration: alcohol-interlock preparation standard, seat-belt reminder standard, driver belt-height adjustment not available, rear three-point belts standard, and automatic door locking standard.
- Existing source registrations and source-to-configuration relations were reused. No new attributes, configurations, sources, source mappings, import specifications or reports were added.
- Duster remained unchanged because its scoped technical/equipment slots were already populated, including particulate-filter=true.
- Do not infer a key count from Keyless Entry. The saved PDFs do not state Rescue Code or a glass sunroof for Jogger; emergency-stop signal is not imported from the saved PDFs. Keep these unresolved unless exact current configuration evidence is registered.
- After this package is validated and merged, return to the stable release candidate. No further data additions are authorized without a new owner instruction; stable release tagging still requires explicit owner approval.

- Follow-up reconciliation: the existing Jogger manual gap-evidence spec now marks the four Extreme 5/7-seat centre-console and steering-wheel-material decisions as `found`, backed by the exact PDF page-3 observations and master IDs 9357, 9358, 9360 and 9361. The existing Jogger scope test now expects 7 unresolved technical slots and 4 found decisions. The separate verified PDF candidate reconciliation was preserved and marked `needs_review`; its candidate classifications were not recomputed.
- Existing-report handling: the already-committed `existing_configuration_missing_data_analysis.json/.md` outputs were synchronized to the current canonical counts so the stale-report guard remains meaningful; the existing metadata remains `needs_review`. No new report was created. The separate verified PDF candidate reconciliation remains `needs_review` because its candidate-level classifications were not recomputed.

- Workflow checkpoint: the automated `docs: refresh verified PDF candidate coverage` commit was followed by this owner-authored checkpoint commit so the PR workflows evaluate a user-authored exact head. Do not merge until the six protected checks pass on that exact head SHA.
- Comparator-scope alignment: the two existing completeness scopes now include `particulate_filter` only for the exact Stepway Extreme manual and Jogger Extreme 5/7-seat manual configurations, keyed to their already-registered configurator source codes and 2026-08-09 evidence date. The Jogger scope file contains 95 source-scoped slot entries (94 unique technical attributes); 7 technical gaps remain, and the missing-evidence spec contains only those seven unresolved decisions.
- The Jogger evidence spec review date is 2027-01-01. Its comparison evidence summary is 7 ambiguous and 0 found because all six resolved slots have been removed from the missing-scope evidence list.


## Owner re-authorized full portfolio missing-value audit — 2027-01-01

- PR #1356 (`data/configurator-residual-facts-jogger-stepway-20270101`) merged to `main` as `71ee5598dc41fb2313eebc3c6924066968a1c1b7`. It adds 8 exact-configuration scalar values and 10 Jogger Extreme 5/7-seat availability records from retained 2026-08-09 configurator PDF evidence; no PDF pages were re-rendered or re-extracted. The six required checks passed on the exact PR head `2ad53a2ac52cf4f5b596b366ef96d280f99a275f`.
- The owner has now re-authorized the missing-value audit across **all 96 active comparator configurations**, superseding the earlier one-off-only data restriction. Do not limit the audit to the previously named Stepway/Jogger/Duster configurations.
- The existing `existing_configuration_missing_data_analysis` is dated 2026-12-23 and is stale relative to the 2027-01-01 merges. Recompute the inventory from current `main` and the current master CSVs before deciding what remains missing.
- Source selection is fact-specific and temporal: current official Polish configurator/R-PLUG for current configuration, equipment, package and availability gaps absent from the already-reviewed cennik; official brochures/technical documentation where they provide more precise technical facts; cenniki for prices, commercial versions and facts they explicitly state. Do not use a rigid global source ranking.
- Reuse already-read cennik, brochure, PDF and configurator evidence. Do not repeat completed extraction. Every value must match the exact model/version/engine/fuel/transmission/seat configuration and retain source/date provenance. Omission is not `not_available`.
- The hierarchy has been added to `project/SOURCE_ASSIMILATION_STANDARD.md` and `project/SOURCE_FIRST_EXTRACTION_WORKFLOW.md` in the current documentation PR.
- Keep the 1.22.0 release candidate paused until the full audit is complete. A public stable release still requires separate explicit owner approval. Preserve all six required checks and protected `main`.

- State-transition validation follow-up: PR #1356 was squash-merged, so its original package branch commit `63d45ee1b911651d2bfcdb1fcd2828d42b6aee32` is not an ancestor of current `main`. The canonical completion anchor in `project/state.json` is therefore the actual merge commit `71ee5598dc41fb2313eebc3c6924066968a1c1b7`, which contains the completed package. The package receipt and source evidence remain unchanged.


## Full portfolio missing-value audit — progress 2027-01-01

- PR #1358 is the active audit package. The existing missing-data analysis has been recomputed from current master data as of 2027-01-01; it now filters historical scope references to active configurations only.
- Portfolio accounting is now explicit: **96 active configurations** = 86 with non-empty source-scoped completeness definitions + 4 Sandero Hybrid 155 configurations with empty expected-slot placeholders + 6 Bigster automatic configurations separately assessed.
- The 86 source-scoped configurations have **27 remaining technical slots** and **10 unique equipment gaps**. The report retains 8 exhausted source candidates and selects no further cennik candidate.
- Four Jogger Expression Eco-G 120 manual values have been added from exact official Dacia Poland web evidence: centre-console variant and steering-wheel material, separately for 5-seat and 7-seat configurations. The source capture is `project/sources/dacia-pl-jogger-expression-current-web-evidence-20270101.md`.
- The Jogger MY26 2026-12-08 cennik has been recorded as exhausted for its nine remaining missing slots. Do not repeat cennik or PDF extraction; continue with current configurator/R-PLUG for current equipment and official brochures/technical documents for technical facts.
- Remaining special scope work: define expected slots for the four Sandero Hybrid 155 configurations; establish technical completeness for six Bigster automatic configurations while preserving the unresolved HDC applicability decision; then continue resolving the 27 technical and 10 unique equipment gaps in the 86 scoped configurations.
- Keep 1.22.0 paused until the full audit is complete. Public release still requires separate explicit owner approval.

## PR #1360 merged — Bigster automatic completeness scope closed — 2027-01-01

- PR #1360 was squash-merged to `main` as `354284795f5f8c92202dbed031f971df7f289559`; final PR head: `54af60d1a594938c7b96c71374d2de6566085a93`.
- All six required checks passed on that exact final head: Python 3.10, Python 3.13, Python 3.14, Package workflow / Windows, Generated documentation / documentation-baseline --check, and Repository state / project-state --check. The final compare before merge showed the PR targeted the then-current main SHA `7ceea4185f18ae85b9bfc120cce4a6ee42b6f0a4`, was zero commits behind, and was mergeable. Squash merge used the expected-head SHA guard.
- The two existing Bigster completeness scopes now define 37 exact technical slots (34 distinct attributes) and 94 equipment attributes for each of the six active automatic configurations. Each configuration reconciles 37/37 source-linked technical slots and 94/94 equipment attributes against the existing Polish MY26 cennik source `src_pl_bigster_price_my26_20261001`.
- No master-data observations, availability records, source registrations, mappings, attributes or configurations were added. The existing HDC applicability question remains a separate unresolved boundary; no HDC value or applicability was inferred.
- The required package-specific change-impact matrix was added after the initial Quality run identified its absence. All checks were rerun on the resulting final PR head before merge.
- The canonical `project/state.json` checkpoint records PR #1360 as complete. The generated `project/STATE_SUMMARY.md` remains semantically unchanged because portfolio/master-data baseline counts and package headings did not change.
- Next: define source-backed expected technical/equipment slots for the four Sandero Hybrid 155 configurations by reconciling already-retained observations, exact source mappings and evidence. Do not repeat cennik/PDF extraction and do not infer a selected configuration from a default configurator state. Then resume the 27 technical and 10 unique equipment gaps in the 86 source-scoped configurations. Keep 1.22.0 paused.


## Sandero Hybrid 155 source-scoped completeness — 2027-01-01

- PR #1362 is open from branch `data/sandero-hybrid155-source-scoped-completeness-20270101`; final exact-head validation is pending. Do not start the next audit package until this PR closes.
- The four active Hybrid 155 configurations now have exact per-configuration, per-source/date expected-slot definitions in `data/reporting/sandero_hybrid155_automatic_completeness.json`. The audit reuses the retained official Polish cennik evidence dated 2026-08-11 and 2026-11-02; no cennik/PDF was re-extracted.
- Each configuration is checked independently against the exact source that supports its observations:
  - Sandero Expression: 30/30 mapped technical slots and 72/72 source-specific equipment attributes.
  - Sandero Journey: 30/30 mapped technical slots and 70/70 source-specific equipment attributes.
  - Sandero Stepway Expression: 20/20 mapped technical slots and 73/73 source-specific equipment attributes.
  - Sandero Stepway Extreme: 20/20 mapped technical slots and 70/70 source-specific equipment attributes.
- Portfolio total for this separate assessment: 100/100 mapped technical slots and 285/285 source-specific equipment observations. The existing master values/availability records and source mappings were reused; no master-data observations, availability rows, source registrations, mappings, attributes or configurations were added or changed.
- The 2026-08-11 full retained extract also contains page-6 model-level dimension diagrams for Sandero and Sandero Stepway. Eleven dimensions map to existing canonical attributes; three interior-width callouts have no matching canonical attribute. These values are deliberately not counted as complete or transferred to Hybrid 155 configurations in this scope pending a dedicated exact-applicability/temporal reconciliation. The 2026-11-02 source separately materializes ten Sandero dimension slots; it does not add Stepway dimension slots. A retained discrepancy includes front overhang 835 mm in the August extract versus 833 mm in the November Sandero observations. Preserve both dated source facts; do not overwrite or infer.
- The existing missing-data report was refreshed in place and retains `needs_review` status. The 86 source-scoped configurations still have 27 technical slots and 10 unique equipment gaps; all eight source-selection candidates remain exhausted. The six Bigster automatic configurations remain separately assessed at 37/37 technical and 94/94 equipment, with HDC applicability unresolved.
- No release assets or tags were changed. Version 1.22.0 remains paused.
- Next: reconcile the deferred August page-6 dimension applicability/mapping boundary from retained evidence, then continue the 27 technical and 10 unique equipment gaps across the 86 source-scoped configurations. Keep current configurator evidence distinct from dated historical cennik observations.


## Sandero MY26 dimension applicability review — 2027-01-01

- PR #1362 merged as `005e4dbe2fdb7399d61a6efaa8f83dadecc8cc2c`. All six required checks passed on its exact final head `73b29e6442bdb10af6004fb5f13aee783bd9ed29`.
- The retained 2026-08-11 full cennik extract contains separate model-level diagrams for Sandero and Sandero Stepway, each with 14 measurements. Eleven measurements map one-to-one to existing canonical attributes: overall length, wheelbase, ground clearance, overall height, height with tailgate open, overall width, width with mirrors, front/rear track, and front/rear overhang.
- Three interior callouts (front width 1408 mm, rear width 1406 mm, cargo width 1026 mm) have no semantically equivalent canonical attribute. Do not collapse them into the generic `interior_width` field or create attributes in this package.
- Although the August source is linked to listed Sandero and Stepway configurations, those are document-level links, not dimension-specific applicability. The retained extract explicitly prohibits cross-grade, cross-powertrain and cross-model-year inference. The August model-level dimensions therefore cannot be transferred to individual Hybrid 155 or other configurations without further explicit applicability evidence.
- The 2026-11-02 source already records ten Sandero dimensions for the two Sandero Hybrid 155 configurations; it has no Stepway dimension slots. Preserve front overhang 833 mm (November Sandero) separately from 835 mm (August model-level diagrams); do not overwrite either.
- No master data, source mappings, reports, counts or comparator values were changed; no PDF was re-extracted. The detailed decision is in `project/sources/sandero_dimension_applicability_review_20270101.md`.
- Next: resolve the remaining 27 technical and 10 unique equipment gaps across the 86 source-scoped active configurations using the fact-specific source hierarchy and retained evidence. Keep version 1.22.0 paused.


## Checkpoint — 2027-01-02, after PRs #1370 and #1371

- PR #1370 merged to `main` as `13c06b86fc38d2c40ed7cf0328bac7fbd9e7a770`: `gear_shift_indicator` is `not_applicable` only for Sandero Stepway Expression and Extreme Eco-G 120 automatic.
- PR #1371 merged to `main` as `8bb27a8accbd094c3d4217a7b3718a89b928853d`: exact current Dacia Shop evidence resolves `centre_console_variant` for those same two Stepway automatic configurations. `key_count` remains unresolved for Stepway Extreme automatic.
- Post-merge required checks on exact merge SHA `8bb27a8accbd094c3d4217a7b3718a89b928853d` all passed: Python 3.10, 3.13, 3.14, Package workflow / Windows, Generated documentation / documentation-baseline --check, and Repository state / project-state --check. Quality run `53283111488` and Repository Baselines run `53283111274` completed successfully. Comparator publication workflow `53283111288` also succeeded.
- Separate non-required workflows failed: Current cennik live report refresh `53283111318` and DKB Autonomous Engine — GitHub Automation `53283111376`. Do not conflate these with the six required checks; investigate only if they become relevant to the active audit.
- The canonical 2027-01-02 report `data/reporting/existing_configuration_missing_data_analysis.json` defines unique equipment slots as (configuration_code, attribute_code). It reports 21 unique missing technical slots, 8 unique missing equipment slots, 7 ranked/exhausted source candidates, and 0 eligible candidates. The prior `project/state.json` portfolio counters (10 equipment, 8 exhausted candidates) were stale after PRs #1370/#1371, not a difference in metric semantics.
- A state-synchronization PR is being prepared on branch `state/sync-post-1370-1371-gap-counts-20270102`; it updates the canonical state to 21 technical / 8 equipment / 7 exhausted candidates and aligns the next action. Do not treat those state edits as merged until verified on `main`.
- Continue the existing full 96-configuration audit using current official Polish configurator/R-PLUG evidence for current configuration/equipment facts and official technical documentation where more precise for technical specifications. All seven previously ranked cennik/PDF source candidates are exhausted; do not repeat completed extraction. Preserve exact configuration/date/provenance. Keep release 1.22.0 paused and do not publish without separate explicit approval.
