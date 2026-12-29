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

## Comparison attribute identity normalization — 2026-12-29
- The owner requested that semantically identical comparison parameters always appear in the same row, regardless of model or source language. This is an owner-directed subtask within the canonical active package `buyer_comparator_interface_finalization_20261229_001`; `project/state.json` remains authoritative.
- Canonical wheel semantics are documented in D-016: `wheel_material` = steel/alloy; `wheel_design` = commercial design (e.g. ERALIA/TAMIA); `wheel_finish` = visual treatment (e.g. bi-tone).
- The current master CSV contains legacy observations under `wheel_finish` whose values are actually material descriptions: 9 `stalowe`, 3 `aluminiowe`, 1 `ciemne stalowe`, and 2 `czarne aluminiowe`. Two further `wheel_finish=black` rows are legitimate finish observations and remain under `wheel_finish`.
- Added presentation-layer normalization in both `tools/_configuration_comparison_base.py` (the actual pairwise comparison report) and `tools/reporting/configuration_shortlist_html.py`: exact Polish/English material aliases map to `wheel_material`; explicit compound descriptors such as “czarne aluminiowe” / “black alloy” produce material and finish display states. Comparison rows are coalesced before pair summaries are counted, so the duplicate wheel-material difference is no longer counted twice. Canonical Polish labels and material/finish value labels are used in comparison HTML. Existing raw values and source provenance are not changed in master data.
- The 422-row attribute catalogue has three exact duplicate English display names: `approach_angle` / `offroad_approach_angle`, `departure_angle` / `offroad_departure_angle`, and `gear_count` / `number_of_gears`. The two angle pairs have identical descriptions and units and are mapped to the established off-road canonical codes for comparison. The gear-count pair is deliberately not merged: one definition says forward gears, the other transmission gears, so their semantics are not proven identical.
- Added Polish labels for the canonical approach/departure angle rows and regression tests for Polish/English wheel aliases, compound values, source preservation, shared comparison keys and duplicate angle-code identity. The comparison workbook/Duster regression expectations were updated for the corrected duplicate-row count (31 → 30).
- No master CSV, source registry, evidence record, import, or data release was changed or added. Validation and publication are pending.
