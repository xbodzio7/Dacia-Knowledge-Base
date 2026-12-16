# Existing documentary evidence reconciliation — 2026-12-13

**Package:** `pdf_existing_documentary_evidence_reconciliation_20261213_001`  
**Status:** in progress — source-to-document mapping pass 11  
**Baseline:** `main` at `6dde173c50af89c60c8f339d18d67bf8aeaec5b4`  
**Input audit:** `data/reporting/pdf_source_page_coverage_audit_20261213.json`

**Latest reconciliation merge:** PR #1059 was squash-merged as `53992338bff48e827155a536401ade710d6f3ae7` after all six required checks passed on exact head `0e7d6cb485dd89171f84e4d46ff85c2f37fb489e`. This pass extends the existing index; it does not repeat extraction or change master data.

## Purpose and evidence rules

The baseline audit identifies 25 registered configuration PDFs that are absent from the existing standardized candidate/native page ledgers. This is a coverage gap, **not evidence that the pages were never processed**. This reconciliation maps existing documentary outputs and preserves the distinction between:

- **Explicit page inventory / review** — an artifact explicitly enumerates physical PDF pages or states that each page was reviewed.
- **Documentary audit / import output** — source-linked report, importer, or master-data output exists, but this alone is not a standardized page receipt.
- **Source-gap disposition** — a bounded review records resolved, unresolved, or source-exhausted slots; it is not proof that every page was processed.
- **Unresolved identity** — path aliases or source bytes still require exact SHA-256 comparison.

No page is declared unprocessed based on absence from the candidate ledger. No page receipt is synthesized from narrative prose. No source row or PDF is duplicated by this report.

## Pass 2 — exact physical-page references recovered from existing import contracts

The following page references were recovered from existing source-specific declarative specs/importers. They identify pages actually cited by prior work; they do **not** claim complete-document review, page rendering, per-page hashes, or standardized operation receipts.

| Source code | Physical pages | Existing evidence | Interpretation |
|---|---:|---|---|
| `src_pl_duster_price_my26_20260703` | 5, 6 | `data/reporting/duster_ecog120_automatic_gap_evidence.spec`; two page-6 cargo value specs; `tools/import_duster_ecog120_automatic_cargo_20260725.py` | Page 5 is a bounded gap-disposition reference; page 6 is tied to imported ISO 3832 cargo observations. |
| `src_pl_jogger_price_my26_20261001` | 3, 4 | `data/imports/jogger_commercial_item_configurations_20261001.csv` | The explicit `source_page` column maps commercial matrix rows to printed pages 3 and 4. |
| `src_pl_bigster_price_my26_20260703` | 4, 5, 6, 7 | `data/imports/bigster_equipment_availability_20260703.csv`; `tools/import_bigster_technical_specifications.py` | Equipment rows cite pages 4/5; the technical importer validates page-6 scalar/range evidence and page-7 dimension text. |

The machine-readable ledger records these separately under `source_page_references`. It intentionally leaves `declared_reviewed_pages` unchanged for these entries: isolated import-page references must not be promoted into claims that all pages were reviewed.

## Mapping of the 25 sources

| Source code | Existing evidence found in repository | Current classification / remaining limitation |
|---|---|---|
| `src_pl_sandero_expression_ecog120_mt_20260626` | `data/reporting/sandero_expression_source_gap_review.md`; `project/packages/sandero-residual-source-closure-20260801.md`; `reports/recovered/dkb_source_coverage.md` | Source-gap disposition and source-linked coverage/import history. No standardized physical-page receipt identified yet. |
| `src_pl_sandero_journey_ecog120_mt_20260626` | `data/reporting/sandero_journey_source_gap_review.md`; `project/packages/sandero-residual-source-closure-20260801.md`; `reports/recovered/dkb_source_coverage.md` | Source-gap disposition and source-linked coverage/import history. No standardized physical-page receipt identified yet. |
| `src_pl_sandero_stepway_essential_ecog120_mt_20260626` | `data/reporting/sandero_stepway_essential_source_gap_review.md`; `tools/import_sandero_stepway_essential_source_gap_20260626.py`; `tools/close_stepway_essential_reporting_dependencies_20260801.py` | Review states page-by-page inspection against bounded scope records; exact physical-page list/receipt still needs extraction from the source report and import contract. |
| `src_pl_sandero_stepway_expression_ecog120_at_20260626` | `data/reporting/sandero_stepway_expression_auto_source_gap_review.md`; `tools/close_stepway_expression_auto_reporting_dependencies_20260801.py` | The report explicitly says page-by-page inspection against 14 unique gap decisions. This is a review claim, not a standardized page receipt; no physical-page list/digest is supplied. |
| `src_pl_sandero_stepway_expression_ecog120_mt_20260626` | `data/reporting/sandero_stepway_expression_source_gap_review.md`; `tools/close_stepway_expression_reporting_dependencies_20260801.py` | The report explicitly says page-by-page inspection against 20 scope records / 10 unique technical slots and records six exact imports. It does not enumerate physical pages or bind operation/output digests. |
| `src_pl_sandero_stepway_extreme_ecog120_at_20260626` | `reports/recovered/dkb_source_coverage.md`; `data/reporting/existing_configuration_missing_data_analysis.md`; `data/reporting/dacia_portfolio_missing_data_backlog_refresh_20261211_001.md` | Existing completeness/gap dispositions; exact page-level review artifact not yet confirmed. |
| `src_pl_sandero_stepway_extreme_ecog120_mt_20260626` | `reports/recovered/dkb_source_coverage.md`; `data/reporting/existing_configuration_missing_data_analysis.md`; `data/reporting/dacia_portfolio_missing_data_backlog_refresh_20261211_001.md` | Existing completeness/gap dispositions; exact page-level review artifact not yet confirmed. |
| `src_pl_duster_price_my26_py25_20260206` | `project/reviews/duster-source-intake.md`; `project/reviews/duster-catalog-bootstrap.md`; `project/reviews/duster-technical-specification-import.md`; `project/reviews/duster-catalog-price-import.md`; `tools/duster_technical_specifications.py` | Extensive source-linked import history. Page 9 is explicitly referenced for WLTP/CO₂ observations; other import page references must be inventoried from specs before receipt creation. |
| `src_pl_jogger_price_my26_20260401` | `project/reviews/jogger-source-binary-archival.md`; `project/reviews/jogger-page6-source-completion.md`; `project/reviews/jogger-wltp-efficiency-range-import.md`; `project/reviews/jogger-equipment-availability-import.md`; `project/reviews/jogger-lpg-capacity-modeling.md` | Explicit source-linked page-6 work and multiple import outputs. Exact page receipts and operation/output digests are not yet standardized. |
| `src_pl_sandero_stepway_price_my26_20260703` | `data/reporting/interface_source_coverage_repair.json`; `tools/import_sandero_stepway_catalog_completion.py`; `data/master/commercial_items.csv` | Existing source-linked catalogue/import outputs; page-level provenance should be extracted from import specs and repair report. |
| `src_pl_duster_price_my26_20260703` | `data/reporting/duster_ecog120_automatic_gap_evidence.spec`; `project/packages/duster-ecog120-automatic-cargo-emissions-review-20260725.md`; `tools/import_duster_ecog120_automatic_cargo_20260725.py` | Bounded source-gap evidence and import package; exact pages are available in the spec but not yet transcribed into a common receipt. |
| `src_pl_jogger_price_my26_20260703` | `project/packages/jogger-my26-fog-light-superseding-observations-20260731.md`; `tools/import_jogger_fog_light_superseding_observations.py`; `tools/jogger_catalogue_price_history.py` | Dated source comparison and import outputs; exact reviewed pages and page-operation receipts remain to be normalized. |
| `src_pl_bigster_price_my26_20260703` | `tools/import_bigster_equipment_commercial.py`; `tools/import_bigster_technical_specifications.py`; `data/master/commercial_items.csv` | Equipment/commercial and technical import outputs exist; exact source-page inventory must be extracted from importer specs. |
| `src_pl_spring_price_my25_stock_20260708` | `project/source-audit/spring-price-my25-stock-20260708-page-inventory.md`; `project/source-audit/spring-evidence-ledger-20260802.md`; `project/packages/legacy_pdf_full_assimilation_spring_sources_001.md` | Explicit six-page inventory; report says every page was reviewed as parsed text and rendered page image. It supplies source SHA-256 and per-page content classifications, but no per-page text/render digest or operation/output digest. Reuse this inventory; do not re-render solely to recreate prose. |
| `src_pl_duster_price_my26_20260901` | `data/reporting/duster_price_20260901_full_documentary_audit.json` | Full documentary audit exists; source URL and SHA-256 are registered. Audit has no page array, so it remains a documentary audit claim, not a standardized page receipt. |
| `src_pl_sandero_stepway_price_my26_20261001` | `data/reporting/sandero_stepway_price_list_20261001_reconciliation_001.json` | Explicit full review of physical pages 1–9, with supplied-file SHA-256. Page list is explicit; per-page operation/output hashes are not recorded in this artifact. |
| `src_pl_jogger_price_my26_20261001` | `project/packages/jogger-price-list-2026-10-01-commercial-matrix-completion.md`; `data/reporting/jogger_my26_20261001_paint_and_heated_seat_applicability_review_20261119_001.md`; `tools/import_jogger_price_list_commercial_matrix_20261001.py` | Source-linked commercial import and later applicability review. Extract exact page references from package/spec before recording them as page receipts. |
| `src_pl_bigster_price_my26_20261001` | `project/reviews/bigster-price-list-20261001-technical-scalar-reconciliation.md`; `data/reporting/bigster_my26_20261001_hdc_applicability_evidence_review_20261119_001.md`; `project/packages/bigster-price-list-20261001-20261102-commercial-matrix-import.md` | Source-linked technical, HDC and commercial reconciliation; archive identity and SHA-256 are documented. Exact physical pages need extraction from each report. |
| `src_pl_duster_price_my26_20261001` | `data/reporting/duster_price_20261001_full_documentary_audit.json` | Ten-page full-document review claim and comparison to 2026-09-01. The audit explicitly says SHA-256 was unavailable under web-only access; source identity must not be retroactively treated as hash-verified. |
| `src_pl_bigster_price_my26_20261102` | `project/packages/bigster-my26-20261102-source-binary-recovery.md`; `project/packages/bigster-my26-20261102-hybrid155-voltage-reconciliation-20261212.md`; `data/reporting/bigster_my26_20261102_hybrid155_voltage_import_20261212_001.md` | Binary recovery and exact page-6 voltage reconciliation exist; source SHA-256 is registered. Other commercial review pages remain to be consolidated. |
| `src_pl_duster_price_my26_20261102` | `project/packages/duster-my26-20261102-page9-dimension-crosswalk-2026-11-19.md`; `project/packages/duster-price-list-20261102-commercial-reconciliation.md`; `data/reporting/duster_my26_20261102_dimension_diagram_crosswalk_review_20261119.md` | Exact page-9 diagram crosswalk plus commercial reconciliation; source SHA-256 registered. Exact page-9 receipt metadata still needs normalization. |
| `src_pl_sandero_stepway_price_my26_20261102` | `project/packages/fuel-tank-capacity-semantics-foundation-20261118.md`; `data/reporting/sandero_my26_20261102_interior_dimensions_and_trim_semantics_review_20261119_001.md`; `project/sources/sandero_stepway_catalogue_price_history_review.json` | Source-linked semantic and price-history work; explicit physical page references exist in reports but need consolidation. |
| `src_pl_spring_price_my26_20260206` | `project/packages/spring-my26-price-commercial-matrix-import-20261116.md`; `data/reporting/spring_my26_price_commercial_matrix_reconciliation_20261116.md`; `project/packages/spring-my26-dimension-and-dc40-review-20261120.md` | Existing physical-page references normalized for pages 1, 3, 4, 5 and 6; import references remain distinct from the bounded page-5 review and page-6 imported dimension observations. |
| `src_pl_jogger_price_my26_20261102` | `project/packages/jogger-my26-20261102-source-capture.md`; `data/source_intake/jogger_my26_20261102_capture.json`; `data/reporting/jogger_my26_20261102_source_registration_and_paint_reconciliation_20261121_001.json` | Nine-page source capture includes full-document SHA-256, page count, per-page text SHA-256 values and a page-by-page comparison with the prior edition. This is an existing text-page inventory and must be reused. It lacks render hashes and a standardized operation receipt; do not re-extract its pages. |
| `src_pl_striker_price_my26_20261102` | `project/packages/striker-my26-catalogue-price-import-20261122.md`; `data/reporting/striker_my26_technical_data_review_20261124_001.md`; `data/reporting/striker_my26_priced_options_packages_matrix_20261124_001.md`; `project/reviews/striker-my26-p-marker-and-package-composition-evidence-review-2026-11-24.md` | Existing physical-page references normalized for pages 4, 5, 6 and 7: package cross-check, priced-options matrix, technical scalar/range observations and dimension diagram. |


## Machine-readable documentary evidence index and validation

The first reconciliation pass has now been materialized as:

- `data/reporting/pdf_source_documentary_evidence_ledger_20261213_001.json`
- validator: `tools/pdf_source_documentary_evidence_ledger.py`
- regression tests: `tools/test_pdf_source_documentary_evidence_ledger.py`
- CLI: `python tools/dkb.py pdf-source-documentary-evidence-ledger`
- CI integration: `.github/workflows/quality.yml` runs the validator and its regression tests.

The index contains exactly 25 entries, one for each PDF source in the baseline audit, and references 65 existing evidence artifacts. A recursive Git-tree check confirmed that all 65 referenced paths exist on this branch. The index is intentionally conservative:

- 10 entries contain explicit physical-page references or reviewed-page lists; this does not mean all ten have standardized page receipts.
- One entry (Jogger MY26 2026-11-02) has per-page text SHA-256 values already stored in the existing capture JSON.
- Zero entries in this set have per-page render SHA-256 values represented in the new index.
- The Duster MY26 2026-10-01 source SHA-256 remains null, matching the source registry; the validator rejects any invented or mismatched hash.
- Every source entry must match its `sources.csv` source code, file path and SHA-256, and every cited artifact must exist. Duplicate/missing source codes, invalid page lists, unsupported evidence classes and missing artifacts fail validation.

This index is a documentary cross-reference and integrity guard, not a replacement for the candidate/native page ledgers and not a page-operation receipt system. It deliberately does not convert report prose into machine-verifiable receipts. The validator and tests are now part of the repository quality workflow, so future edits to this index will be checked automatically.

## Source identity and alias exceptions

The seven paths reported as unregistered by the baseline audit have now been compared against the recursive Git tree at baseline commit `6dde173c50af89c60c8f339d18d67bf8aeaec5b4`. Identical Git blob object IDs prove byte-for-byte identity within the repository (same Git blob, not merely similar filenames):

| Alias paths | Git blob object ID | Result |
|---|---|---|
| `PDF/Cenniki/DACIA BIGSTER cennik MY26 20261001.pdf` and `owner_supplied/2026-10-01/d477c604e8.pdf` | `fbdd72191b02db3cbd741d17d7c92e6d6d7ec28c` | Exact duplicate bytes; existing Bigster 2026-10-01 source. |
| `PDF/Cenniki/DACIA DUSTER cennik MY26 20260901.pdf` and `owner_supplied/2026-09-01/46301fd879.pdf` | `ed4e5b99f695099526c1f015929c71048aa21b8a` | Exact duplicate bytes; existing Duster 2026-09-01 source. |
| `PDF/Cenniki/DACIA JOGGER cennik MY26 20261001.pdf` and `owner_supplied/2026-10-01/f5cdbd7878.pdf` | `1de5422e6c2ea211f0c6afd17f4e7b2130616b59` | Exact duplicate bytes; existing Jogger 2026-10-01 source. |
| `PDF/Cenniki/DACIA SANDERO cennik MY26 20261102.pdf` and `owner_supplied/2026-11-02/3b4618d7da.pdf` | `193f0bb418de1ddcdb2f5f26a4a9c73bdf3bf5b6` | Exact duplicate bytes; existing Sandero/Stepway 2026-11-02 source. |
| `PDF/Cenniki/DACIA SANDERO cennik MY26 20261001.pdf` and `owner_supplied/2026-10-01/691228b661.pdf` | `edd89a0c1439f42c8ba9bcc49179cc65371786d6` | Exact duplicate bytes; existing Sandero/Stepway 2026-10-01 source. |
| `PDF/Cenniki/DACIA DUSTER cennik MY26 20261102.pdf` and `owner_supplied/2026-11-02/f07ca0a87f.pdf` | `01a33dd3ffaef294838a4953960107a14e41511b` | Exact duplicate bytes; existing Duster 2026-11-02 source. |

The six duplicate pairs account for all seven paths reported by the baseline audit: the Duster 2026-09-01 record is registered by remote URL, so both local aliases appear unmatched; the other five pairs each have one canonical registered path. The alias exception is therefore explained without adding any source record. No file was deleted or renamed.

The source registry still has two Duster records whose `file_path` is an official remote URL: 2026-09-01 and 2026-10-01. The 2026-09-01 record has a valid SHA-256 and two exact local aliases above. The 2026-10-01 record has no SHA-256 and no archived PDF alias identified in the tracked tree.

## Missing Duster SHA-256

`src_pl_duster_price_my26_20261001` has no registered SHA-256 and its `file_path` is the unversioned official URL `https://cdn.group.renault.com/dac/pl/pdf/cenniki/duster-price.pdf`. The ten-page documentary audit explicitly records `sha256_status: not_available_from_web_only_source_access`. Do not copy the 2026-09-01 or 2026-11-02 digest, infer a hash from the URL, or assign a digest until the exact 2026-10-01 bytes are available and hashed. The report's comparison to the 2026-09-01 edition is documentary evidence, not proof of byte identity.

## Next reconciliation steps

1. Inspect the 25 source-specific reports/import specifications and extract their declared physical pages into a source-to-page matrix. Keep page-level review claims separate from machine-verifiable operation receipts.
2. Reuse the Spring MY25 six-page review inventory and Jogger MY26 nine-page text-hash capture as existing page work. Determine whether a canonical receipt can reference these artifacts without repeating extraction; render hashes are not present in the cited outputs.
3. Alias reconciliation is now complete for all seven unmatched tracked paths: six exact duplicate pairs were proven by identical Git blob object IDs. Preserve all files; do not create new source rows or duplicate archives.
4. Recover the exact 2026-10-01 Duster PDF bytes before resolving its missing SHA-256. If unavailable, retain the explicit unresolved status.
5. Design the durable operation receipt as an extension of the existing canonical evidence architecture. Required identity: source code + source SHA-256 + physical page + operation type + output digest. Include explicit empty/no-candidate outcomes. Do not equate candidate inventory or narrative report claims with semantic review.
6. Add tests for source identity, duplicate receipts, page bounds, empty outcomes, deterministic output digests and no-repeat behavior before broadening the guard.

## Progress and non-claims

- All 25 source codes were cross-referenced to existing repository artifacts in this first mapping pass.
- Follow-up inspection confirmed explicit page-by-page review claims for three Sandero Stepway 2026-06-26 sources, a six-page Spring MY25 page inventory, and a nine-page Jogger MY26 page-text-hash capture. These are differentiated as review claims / inventories rather than overstated as complete standardized receipts.
- This is a documentary cross-reference only; it does **not** certify that every listed source has a complete page receipt.
- All seven unmatched tracked paths are explained by six byte-identical alias pairs, proven by identical Git blob object IDs in the baseline Git tree.
- The Duster 2026-10-01 SHA-256 remains unresolved.
- No PDF was re-extracted, no source record was added, and no existing master-data observation was changed during this pass.


## Pass 3 — Spring and Striker page references recovered (2026-12-13)

The existing import/review artifacts support additional physical-page references without reopening either PDF:

| Source code | Pages | Evidence class | Existing artifact basis |
|---|---:|---|---|
| `src_pl_spring_price_my26_20260206` | 1, 3, 4 | `import_spec_page` | Existing price/commercial import contract and reconciliation report. |
| `src_pl_spring_price_my26_20260206` | 5 | `page_inventory_reference` | Focused dimension review cites wheel-size technical footnotes. |
| `src_pl_spring_price_my26_20260206` | 6 | `imported_observation_page` | Existing dimension review records the diagram and two ground-clearance observations imported for Expression and Extreme. |
| `src_pl_striker_price_my26_20261102` | 4 | `page_inventory_reference` | Existing priced-options report records the panoramic-roof cross-check. |
| `src_pl_striker_price_my26_20261102` | 5 | `import_spec_page` | Existing priced-options/packages matrix. |
| `src_pl_striker_price_my26_20261102` | 6, 7 | `imported_observation_page` | Existing technical review records scalar/range imports on page 6 and vector-dimension imports on page 7. |

These are explicit references to existing work, not new page extraction, new semantic review, or standardized page-operation receipts. Existing `declared_reviewed_pages` values were not broadened: isolated source-page references must not be promoted into complete reviewed-page inventories.


## Pass 4 — Jogger and Sandero Stepway page references recovered (2026-12-13)

Existing fixed import contracts support these additional references without reopening any PDF:

| Source code | Pages | Evidence class | Existing artifact basis |
|---|---:|---|---|
| `src_pl_jogger_price_my26_20260401` | 5 | `imported_observation_page` | The existing superseding fog-light observation import explicitly binds the April baseline observation to printed page 5. The pre-existing page-6 review inventory remains unchanged. |
| `src_pl_jogger_price_my26_20260703` | 4 | `imported_observation_page` | The same import contract explicitly binds the July superseding observation to printed page 4. |
| `src_pl_sandero_stepway_essential_ecog120_mt_20260626` | 2, 5, 6 | `imported_observation_page` | The fixed source-gap import script assigns wheel finish to page 2, torque RPM ranges to page 5, and dimensions/ground-clearance observations to page 6. |

These are references to page numbers already embedded in source-bound import contracts. They do not broaden declared full-page review inventories, certify visual review, or create operation receipts. No PDF was downloaded, rendered or re-extracted, and no master data was changed.


## Pass 5 — Duster, Bigster and Sandero page references recovered (2026-12-14)

The next three source-specific artifacts were reconciled using their existing source-bound reports and import specifications. No PDF was downloaded, rendered, re-extracted or re-reviewed.

| Source code | Physical pages | Evidence class | Existing artifact basis |
|---|---:|---|---|
| `src_pl_duster_price_my26_20261102` | 9 | `imported_observation_page` | The completed page-9 visual crosswalk maps the dimension diagram to six exact configurations; three fixed value specs bind 18 existing front-track, rear-track and ground-clearance observations to the page. |
| `src_pl_bigster_price_my26_20261102` | 6 | `imported_observation_page` | The fixed Hybrid 155 voltage import spec explicitly sets `source_page: 6` and maps the 280 V value to three exact 4x2 configurations; the existing report records the same source/date/page. |
| `src_pl_sandero_stepway_price_my26_20261102` | 2, 3, 6 | `gap_review_page` | The existing semantic review explicitly identifies pages 2, 3 and 6 and records unresolved marketing/trim/dimension semantics. No unsupported master-data observations were created. |

The ledger records 11 of the 25 sources with explicit source-page references, comprising 27 page-reference records. The three additions are deliberately classified by evidence type: Duster and Bigster pages cite already imported observations; Sandero pages cite bounded review findings only. The Bigster report's `needs_review` status and Sandero's unresolved findings remain unchanged. Duster's already declared page-9 reviewed-page list is preserved; no other reviewed-page inventory was broadened.

This pass does not create page-operation receipts, page hashes or full-document review claims. The missing SHA-256 for `src_pl_duster_price_my26_20261001` remains unresolved. No source registry records, master data, PDF binaries or branch protections were changed.


## Pass 6 — Duster MY26/PY25 catalogue and technical page references recovered (2026-12-14)

Existing source-bound catalogue and technical import artifacts support three additional physical-page references for `src_pl_duster_price_my26_py25_20260206`. This pass reuses prior outputs and import contracts; no PDF was downloaded, rendered, re-extracted or re-reviewed.

| Physical page | Evidence class | Existing artifact basis | Interpretation |
|---:|---|---|---|
| 1 | `imported_observation_page` | `project/reviews/duster-catalog-price-import.md`; `project/reviews/duster-catalog-bootstrap.md` | The catalogue-price review records 24 explicit gross catalogue prices from the page-1 matrix; the bootstrap review independently identifies the page-1 version/powertrain matrix. Promotional discounts and financing claims remain excluded. |
| 8 | `imported_observation_page` | `tools/duster_technical_specifications.py`; `project/reviews/duster-technical-specification-import.md` | The fixed technical generator binds `source_page: 8` to existing page-8 performance/technical observations, including the standing-kilometre value. |
| 9 | `imported_observation_page` | `tools/duster_technical_specifications.py`; `project/reviews/duster-technical-specification-import.md` | The fixed technical generator binds `source_page: 9` to existing WLTP/CO₂ observations; the review records 20 dated page-9 observations and the printed 2025-10-01 as-of statement. The pre-existing declared reviewed-page list remains `[9]`. |

The ledger now contains 12 of the 25 scoped sources with explicit page references, comprising 30 reference records. Page 1 is supported by existing price-import documentation, while pages 8–9 are bound by the fixed source-page contract in the technical generator. These references do not create a full-page inventory, page hashes or standardized operation receipts. No master data, source registry rows, source binaries or existing page-review claims were changed.


## Pass 7 — Bigster MY26 2026-10-01 HDC and technical page references (2026-12-14)

Two page references were recovered from existing source-specific artifacts for `src_pl_bigster_price_my26_20261001`:

| Printed page | Evidence class | Existing artifact basis | Interpretation |
|---:|---|---|---|
| 4 | `gap_review_page` | `data/reporting/bigster_my26_20261001_hdc_applicability_evidence_review_20261119_001.md` | The focused review explicitly identifies page 4, quotes the HDC qualifier and grade-level matrix, and preserves the unresolved applicability truth table as `Do sprawdzenia`. This is a bounded review reference, not a resolved master-data claim. |
| 6 | `imported_observation_page` | `project/reviews/bigster-price-list-20261001-technical-scalar-reconciliation.md`; `tools/import_bigster_technical_specifications.py` | The existing source-specific technical import reconciles 150 dated observations from the printed page-6 technical table across six exact configurations. These observations are not reimported. |

The ledger now contains 13 of the 25 scoped sources with explicit page references, comprising 32 reference records. The source's declared full-document reconciliation is not converted into a complete page-by-page inventory. No PDF was downloaded, rendered, re-extracted or re-reviewed; no master data, source registry rows, source binaries or source hashes were changed.


## Pass 8 — Sandero/Stepway MY26 2026-07-03 import-page references (2026-12-14)

The existing official source slice and fixed catalogue-completion importer support six additional physical-page references for `src_pl_sandero_stepway_price_my26_20260703`. The source slice selects printed pages 1–6 for configuration, price, equipment, technical and trim imports, and explicitly requires every imported observation to retain raw page and section provenance. The importer defines this exact six-page scope for the raw 2026-07-03 price-list source.

| Physical pages | Evidence class | Existing artifact basis | Interpretation |
|---:|---|---|---|
| 1–6 | `imported_observation_page` | `project/sources/sandero_stepway_catalog_tce_slice_20260703.json`; `tools/import_sandero_stepway_catalog_completion.py` | Fixed source-slice/import contract selects these pages for the bounded configuration, price, equipment, technical and trim import. Each imported observation retains its raw page and section provenance. |

These references document existing source-bound imports only. They do not claim that all pages of the seven-page PDF were reviewed, do not add a page-7 review claim, and do not create page-operation receipts or page hashes. The source's registered SHA-256 remains `5af2dbaf268480ec1e7e6d6e35fd2037b6fba3fb79972026e4f68c08055ba783`. No PDF was downloaded, rendered, re-extracted or re-reviewed; no master data, source registry rows, source binaries or branch protections were changed.

The ledger now contains 14 of the 25 scoped sources with explicit page references, comprising 38 reference records. The one unresolved source SHA-256 remains the Duster MY26 2026-10-01 price list.


## Pass 9 — Sandero Expression and Journey MY26 2026-06-26 imported-observation pages (2026-12-14)

Three exact page references were recovered from existing structured source-gap reviews, the fixed residual-source-closure importer and its package record.

| Source | Printed page | Existing imported evidence | Evidence class |
|---|---:|---|---|
| `src_pl_sandero_expression_ecog120_mt_20260626` | 2 | `wheel_finish = stalowe`, section `Felgi` | `imported_observation_page` |
| `src_pl_sandero_journey_ecog120_mt_20260626` | 2 | `wheel_finish = aluminiowe`, section `Felgi` | `imported_observation_page` |
| `src_pl_sandero_journey_ecog120_mt_20260626` | 4 | `parking_assist_system = standard`, section `Komfort` | `imported_observation_page` |

The exact `source_page` values are present in both the structured source-gap review JSON and the fixed importer's `SPEC_ROWS`; the package record independently states the same page-to-observation mapping. These three records describe only already-imported observations. They do not claim a full page inventory, create page-operation receipts or add page hashes. Existing source SHA-256 values remain unchanged. No PDF was downloaded, rendered, re-extracted or re-reviewed; no master data, source registry rows, source binaries or branch protections were changed.

The ledger now contains 16 of the 25 scoped sources with explicit page references, comprising 41 reference records. The Duster MY26 2026-10-01 price list remains the sole source without SHA-256.


### Additional page-3/page-4 observation evidence for Sandero Expression and Journey

The structured `data/reporting/sandero_ecog120_manual_gap_evidence.json` independently preserves exact `source_code`, `source_page`, and source text for existing alternative-state observations:

| Source | Page | Existing source-linked observations |
|---|---:|---|
| `src_pl_sandero_expression_ecog120_mt_20260626` | 3 | 3.5-inch TFT instrument cluster; Media Display |
| `src_pl_sandero_expression_ecog120_mt_20260626` | 4 | Manual air conditioning |
| `src_pl_sandero_journey_ecog120_mt_20260626` | 3 | 7-inch colour instrument cluster; Media Display |

These are existing source-linked availability observations/alternative states, not newly inferred data. Journey page 4 and the wheel-finish page-2 observations are already covered by the fixed source-closure importer and package evidence above. No broader reviewed-page inventory is asserted.


## Pass 10 — Sandero Stepway MY26 2026-06-26 remaining configuration page references (2026-12-14)

Exact page mappings were recovered from the five existing fixed import specifications and the structured source-gap evidence files. This pass reuses the already committed import outputs; no PDF was downloaded, rendered, re-extracted or re-reviewed.

| Source | Printed pages | Existing source-bound evidence |
|---|---:|---|
| `src_pl_sandero_stepway_essential_ecog120_mt_20260626` | 3, 4 | Existing page-3 TFT/Media Control and page-4 manual-air-conditioning alternative-state evidence; pages 2, 5 and 6 remain as previously recorded. |
| `src_pl_sandero_stepway_expression_ecog120_at_20260626` | 2, 3, 4, 6 | Fixed import specification for wheel finish and technical values on pages 2 and 6; structured configuration evidence for page-3 TFT/Media Display and page-4 manual air conditioning. |
| `src_pl_sandero_stepway_expression_ecog120_mt_20260626` | 2, 6 | Existing structured source-gap review JSON explicitly records wheel finish on page 2 and ground clearance, dimensions and torque-RPM observations on page 6. |
| `src_pl_sandero_stepway_extreme_ecog120_mt_20260626` | 3, 4, 6 | Structured manual evidence for page-3 cluster/Media Display and page-4 air-conditioning state; fixed importer binds parking assistance to page 4 and technical values to page 6. |
| `src_pl_sandero_stepway_extreme_ecog120_at_20260626` | 3, 4, 6 | Structured automatic evidence for page-3 cluster/Media Display and page-4 air-conditioning state; fixed importer binds parking assistance to page 4 and technical values to page 6. |

All new records use `imported_observation_page` and remain source-code-specific. They document existing source-linked observations and alternative-state evidence; they do not assert complete page inventories or page-operation receipts. Existing page references were not duplicated. No master data, source registry rows, source binaries, hashes or branch protections were changed.

The ledger now contains `20` of 25 scoped sources with explicit page references, comprising `58` records. The Duster MY26 2026-10-01 source remains the sole scoped source without SHA-256.


## Pass 12 — source recovery boundary and AE runtime checkpoint (2026-12-14)

The complete tracked Git tree at main commit `8b27e59af0ff926e7580f0da49e8ff22edee011b` was checked for the exact Duster MY26 2026-10-01 price-list binary. No such tracked file exists. The repository contains other Duster cennik editions (2026-07-03, 2026-09-01, 2026-11-02 and MY26/PY25), but none is a valid substitute for the October edition. The source registry points to an unversioned mutable CDN URL; its currently served bytes cannot be attributed to the 2026-10-01 edition without independent version evidence. The October source SHA-256 therefore remains intentionally null and externally blocked pending exact bytes or a verifiable versioned official asset.

The AE schedule-delivery question has also advanced: scheduled run [#49232656955](https://github.com/xbodzio7/Dacia-Knowledge-Base/actions/runs/49232656955) completed successfully on 2026-12-14 at 07:08 UTC. Its raw job log confirms the safety contract, canonical planner, allowlisted ledger executor and validator all passed (20/25 scoped sources with page references, 58 records, one source without SHA-256). This proves schedule delivery occurred at least once, not that every scheduled interval is guaranteed. After PR #1077, push-triggered run [#49244541781](https://github.com/xbodzio7/Dacia-Knowledge-Base/actions/runs/49244541781) also completed successfully on main SHA `8b27e59af0ff926e7580f0da49e8ff22edee011b` with the same semantic ledger validation.

No PDF was downloaded, rendered, re-extracted or re-reviewed in this pass. No master data, source registry rows, source binaries or branch protections were changed.



## Pass 13 — first standardized page-operation receipt (Jogger MY26 2026-11-02, 2026-12-14)

The existing source-capture artifact from workflow run [#44948446147](https://github.com/xbodzio7/Dacia-Knowledge-Base/actions/runs/44948446147), job `136980835720`, supports the first standardized page-operation receipt without repeating any PDF operation.

- Source: `src_pl_jogger_price_my26_20261102`, exact tracked PDF `PDF/Cenniki/DACIA JOGGER cennik MY26 20261102.pdf`.
- Source SHA-256: `94324e97d00e825ed537b525052dacfc436b57984880585e087852411b65a5da`; 2,119,710 bytes; nine pages.
- Operations already executed and evidenced in the raw workflow log: `pdfinfo`; `pdftotext -layout` for full document and each page; `pdftoppm -png -r 120` for all pages; `sha256sum`. Environment: Ubuntu 26.04.1 LTS, runner image `ubuntu-26.04` version `20261116.202.1`, Poppler utilities `26.01.0-2ubuntu0.3`. Python version was not recorded and is deliberately left unspecified.
- All nine page-text outputs and all nine rendered PNGs have recorded SHA-256 digests in `data/source_intake/jogger_my26_20261102_page_operation_receipt.json`. The output page sequence is complete (1–9). The existing source capture manifest remains a separate provenance artifact.
- GitHub Actions artifact ID `14725010364`, name `jogger-my26-20261102-source-capture`, ZIP SHA-256 `bdd797fc01abbd918c5c6914ae76e864e6693b20ebc2e464d68925cb721443e`, 37 files, 5,911,532 bytes. It expires on 2026-12-21. The receipt explicitly records that output bytes are not archived in the repository; after expiry, hashes and workflow provenance remain but page outputs cannot be independently re-hashed from this repository.
- This is a retrospective receipt over retained execution evidence, not a new extraction/render and not a claim that the commands were rerun during receipt creation. No master-data values were changed.

The ledger now records one standardized page-operation receipt and one source with page-render hashes. It still distinguishes operation receipts from imported-observation page references, full-page review inventories and narrative audit claims. The Duster MY26 2026-10-01 source SHA-256 remains null.


## Pass 14 — remaining page-operation receipt eligibility and reliability-guard closure (2026-12-14)

The two remaining receipt candidates were assessed strictly against retained repository evidence; no PDF operation was repeated.

| Source | Retained evidence | Receipt decision |
|---|---|---|
| `src_pl_spring_price_my25_stock_20260708` | Six-page text/rendered review inventory and explicit content audit; no per-page output digests or complete command/environment provenance. | `not_eligible_from_retained_evidence`; do not create a retrospective page-operation receipt and do not re-render solely to create one. |
| `src_pl_sandero_stepway_price_my26_20261001` | Explicit reviewed-page inventory `[1..9]` and exact source SHA-256 `c980c55e273e1db40c8f4e84df5fc849697a36f50afc76988596741bb467a86c`; no per-page output digests or complete operation provenance. | `not_eligible_from_retained_evidence`; do not create a retrospective page-operation receipt and do not re-extract/re-render solely to create one. |
| `src_pl_duster_price_my26_20261001` | Exact October binary is absent from the tracked repository; registered CDN URL is mutable/unversioned; no exact SHA-256. | `externally_blocked`; preserve SHA-256 as `null`. Do not substitute another edition or attribute currently served mutable bytes to October 2026. |

These are evidence-bounded negative decisions, not claims that no historical GitHub artifact could exist outside the retained artifacts inspected. No new operation receipts or page hashes are added. The existing Jogger MY26 2026-11-02 receipt remains the only standardized page-operation receipt in this ledger. The ledger remains at 25 scoped sources, 20 with explicit source-page references, 58 reference records, one page-operation receipt, one source with page-render hashes, one source with page-text hashes, and one source without SHA-256.

**PDF evidence reliability guard: complete.** The receipt eligibility question is resolved without repeating PDF work; the Duster source-identity blocker remains explicitly external and does not prevent proceeding with unrelated source packages.

## Corrected next package selection

A stale task pointer in the prior canonical state named the Spring MY26 2026-02-06 dimension/DC 40 kW review. That package was already completed in PR #870 and is documented in `project/packages/spring-my26-dimension-and-dc40-review-20261120.md`; the later Striker P-marker/package review is also complete. Neither is to be repeated.

The current `official_dacia_brochure_portfolio_readiness_review_20261126` identifies `sandero_stepway_full_brochure_inventory_and_source_to_master_reconciliation_20261126_001` as the highest-priority next package. It covers the registered 21-page Sandero Stepway brochure, while explicitly excluding duplicate work on pages 17–19. The canonical state now advances to that package. No master data changed in this closure.


## Correction — superseded Stepway next-package pointer (2026-12-14)

A subsequent current-main cross-check found that the 2026-11-26 brochure readiness report's Stepway recommendation had already been completed after that report was generated. The 21-page Stepway inventory is complete (`data/reporting/sandero_stepway_full_brochure_inventory_review_20261126.json`, 706 candidates, all 21 pages inventoried), and the follow-up visual/source-to-master reconciliation is complete (`data/reporting/sandero_stepway_remaining_brochure_visual_semantic_reconciliation_20261208.json`, status `complete_with_verified_scalar_imports_and_explicit_deferrals`). The Sandero hatchback residual gap closure is also complete in PR #1049/#1052. Therefore the Stepway package must not be reselected or repeated.

The canonical next task is corrected to `official_dacia_brochure_portfolio_readiness_refresh_20261214_001`: reconcile the six registered brochure sources against latest merged reports and current master data, then select exactly one genuinely incomplete high-yield source scope. The 2026-11-26 readiness report is retained as historical evidence, not treated as a live backlog. No master data changed in this correction.


## Pass 8 — Bigster and Striker current-source import references consolidated (2026-12-16)

Existing source-specific artifacts were rechecked before any new PDF operation. The documentary ledger now records these additional current-source page references:

| Source | Printed pages | Evidence class | Existing artifact basis | Boundary |
|---|---:|---|---|---|
| Bigster MY26 2026-11-02 | 4–5 | `import_spec_page` | `data/reporting/bigster_price_list_20261001_20261102_commercial_matrix_reconciliation.json` | Existing dated option/package mappings only; no equipment availability or full-page semantic review is claimed. |
| Striker MY26 2026-11-02 | 3 | `imported_observation_page` | `data/reporting/striker_my26_equipment_page3_5_matrix_import_20261209_001.json` | Reuses the existing report's explicit reviewed_pages [3, 4, 5] and 682 equipment observations. |

Previously recorded Striker references for pages 4–7 and Bigster page 6 remain unchanged. The six remaining lookup targets are still Bigster pages 2, 3, 7 and 8, and Striker pages 2 and 8. The targeted repository search did not locate source-specific review receipts for those targets; this is not proof they were never reviewed. Do not re-extract or re-review until existing workflow artifacts, reports or receipts have been checked further. No PDF operation, master-data change, source-registry change or page-operation receipt was created in this pass.


## Pass 9 — Striker pages 2 and 8 reused from retained source-text artifact (2026-12-16)

- Source identity: `src_pl_striker_price_my26_20261102`, SHA-256 `d9e1e874ceaf2b65faf37650ad7be4b9a7c9710ee1d09cbdee5856c286e62d35`, eight pages.
- Reused workflow artifact #14963738199 from run #45487054378 (main SHA `5695c54ba971e710ac381e3a52b9f5f27d8d18c5`). The downloaded ZIP SHA-256 independently matches the GitHub artifact digest `058dd3f3708ab4f887d4f0d0997837dae3952fbc6e093db147482fb448b09a5c`; the embedded capture manifest matches source SHA, file size and page count.
- Physical/printed page 2: narrative product-marketing content (Light Visio, comfort, luggage area, panoramic glass roof, YouClip, USB-C and other convenience features). It does not provide trim/configuration applicability. Existing page-3–5 equipment evidence and page-4 roof cross-check remain authoritative; no new availability rows are inferred.
- Page 8: legal/commercial terms, financing/rental, warranty and offer conditions. The explicit offer-status date is 02.11.2026. These terms are outside vehicle-configuration master scope.
- Durable receipt: `data/reporting/striker_my26_pages_2_8_existing_text_artifact_review_20261216_001.json`. Page text and render hashes are preserved there. Striker page-specific evidence now covers all eight pages through existing imports/reviews plus this receipt; no PDF extraction/rerendering was repeated.
- Result: zero new observations, availability rows, import specifications, source registry changes or master-data mutations. Striker's six previously identified semantic deferrals remain unchanged.


## Current-source catalogue price confirmations — 2026-12-16

A row-level confirmation receipt, `data/reporting/dacia_my26_reused_catalogue_price_confirmations_20261216.json`, records 27 exact matches between current 2026-11-02 official cenniks and existing catalogue-price master rows: 16 Duster and 11 Jogger. All amounts match. Existing `price_date` and `source_code` values are intentionally preserved: Duster prices remain effective from 2026-09-01 and Jogger prices from 2026-10-01. The current source edition date (2026-11-02) and the check date (2026-12-16) are separate confirmation metadata. No duplicate price rows or master-data mutations were made.
