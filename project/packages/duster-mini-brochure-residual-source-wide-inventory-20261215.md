# Duster Mini Brochure Residual Source-Wide Visual Inventory and Reconciliation

- Package ID: `duster_mini_brochure_residual_source_wide_inventory_20261215_001`
- Kind: source brochure assimilation
- Status: complete (closed after final source-to-master reconciliation on 2026-12-17)
- Selected: 2026-12-15
- Source code: `src_pl_duster_mini_brochure_20251020`
- PDF: `PDF/Broszury/DACIA DUSTER mini broszura 20251020.pdf`
- Source SHA-256: `84040b64bd67391cce4a99ada3021b0ad1a493f9430a666783e4632dd6ce85e8`
- Pages: 25
- Existing text candidate rows: 1,047
- Master data changes at selection: none

## Purpose

Complete the residual source-wide page-level visual inventory and source-to-master classification for the archived Polish Duster Mini brochure dated 2025-10-20. The existing text candidate ledger already covers all 25 pages. This package must reuse that extraction and all prior page-specific review/import evidence, visually inspect only the exact residual pages, and import only independently verified source-backed gaps.

## Existing evidence to reuse — never repeat

The following physical pages already have targeted visual/semantic review and must not be re-rendered or re-reviewed:

- Pages 15–17.
- Pages 20–23.

Reuse these registered reports and their exact dispositions:

- `data/reporting/duster_mini_page20_exact_scalar_import_closure.json`
- `data/reporting/duster_mini_equipment_page21_22_gap_import_20261104.json`
- `data/reporting/duster_mini_equipment_page22_ambiguity_review.json`
- `data/reporting/duster_mini_equipment_page23_ambiguity_review.json`
- `data/reporting/duster_mini_speaker_count_import_20261211_001.json`

Also reuse the source-wide portfolio diagnostic:

- `data/reporting/official_dacia_brochure_portfolio_readiness_refresh_20261214_001.json`

The source archive identity and all evidence must be rechecked against current `main` before execution. Candidate-ledger presence is not proof of visual review or semantic disposition.

## Exact residual scope

Only these 18 physical PDF pages are in scope:

- Pages 1–14.
- Pages 18–19.
- Pages 24–25.

The existing candidate ledger contains 460 rows on these pages, all currently classified as `unreviewed_candidate`. Per-page counts:

| Physical page | Candidate rows |
|---:|---:|
| 1 | 1 |
| 2 | 20 |
| 3 | 12 |
| 4 | 17 |
| 5 | 23 |
| 6 | 29 |
| 7 | 22 |
| 8 | 31 |
| 9 | 27 |
| 10 | 18 |
| 11 | 40 |
| 12 | 46 |
| 13 | 10 |
| 14 | 18 |
| 18 | 49 |
| 19 | 48 |
| 24 | 32 |
| 25 | 17 |
| **Total** | **460** |

Candidate kinds across the residual scope:

- 108 headings
- 275 unclassified text
- 63 table rows
- 8 scalar text
- 1 range text
- 5 availability text

These are extraction candidates, not 460 missing master-data attributes. Deduplicate them against current accepted observations, import specifications, source/configuration links, availability records, ranges, and stronger dated official cenniki before considering any mutation.

## Required execution sequence

1. Revalidate the exact source SHA-256, 25-page count, candidate-ledger source identity and all existing receipt/report identities.
2. Reuse the existing 25-page text inventory; do not rerun `pdftotext`, OCR or recreate candidate rows.
3. Render and visually inspect only pages 1–14, 18–19 and 24–25. Record physical page index, exact source SHA, renderer/tool version, DPI, image SHA-256 and artifact identity.
4. Classify every material fact/candidate as exact existing coverage, exact new import candidate, corroboration, context-only, accessory/option-only, conflict or unresolved.
5. Reconcile against current source-linked Duster configurations and stronger dated official Polish price lists/equipment matrices.
6. Preserve exact powertrain/fuel/transmission applicability. In particular, the brochure Eco-G 120 column is manual-only; do not populate automatic configurations. Do not infer Duster 4x4 dimensions without exact source/configuration support. Hybrid-G 150 4x4 remains blocked unless an exact active configuration is independently verified.
7. Import only exact independently verified gaps. If none remain, close review-only with zero master mutation.
8. Publish a durable report pair, register report dependencies and page-operation receipts, and update the source audit only after the full evidence reconciliation is complete.

## Acceptance criteria

- All 25 pages have a complete inventory status, with prior reviewed pages 15–17 and 20–23 reused by exact evidence reference.
- Exactly the 18 residual pages are newly rendered/reviewed; no completed page is repeated.
- All 460 residual candidate rows receive a durable semantic disposition or an explicitly justified grouped disposition.
- Every proposed import has exact source excerpt/page, source/configuration link, active configuration identity, canonical attribute contract and duplicate check.
- No inferred fuel, transmission, grade, drivetrain or equipment applicability.
- No duplicate import or master mutation without independently verified exact evidence.
- Source-level coverage is not marked complete until all 25 pages and all material facts are classified.

## Explicit non-goals

- No re-extraction of the 25-page PDF.
- No rerender/review of pages 15–17 or 20–23.
- No repetition of the existing page 20 scalar imports, pages 21–22 availability imports, or page 22/23 ambiguity reviews.
- No broad cennik re-audit where current dated evidence already resolves the fact.
- No treating candidate counts as missing-parameter counts.

## Activation gate

This manifest is preparatory only. Do not activate it in `project/state.json` until the completed Sandero package has been formally closed in canonical state and the portfolio report/state provenance blockers have been resolved.

## Render-only execution activated — 2026-12-17

- Workflow: .github/workflows/duster-mini-brochure-render-only.yml
- Runner: tools/duster_mini_brochure_render_only.py
- Fixed physical-page allowlist: 1-14, 18-19, 24-25 (18 pages).
- Excluded prior-reviewed pages: 15-17 and 20-23.
- The runner verifies the exact source SHA-256 and 25-page count, renders at 120 DPI, and records an image SHA-256 for each page.
- Text extraction and OCR are explicitly disabled; the existing 1,047-row candidate ledger is reused unchanged.
- The DKB Autonomous Engine dispatches this fixed workflow only when this exact package is active in canonical state. Any prior workflow run blocks automatic repeat dispatch; recover its artifact or investigate before an explicit retry.
- The render artifact is an evidence input only. It does not import data or mutate master CSVs.


## Residual render and first verified gap closure — 2026-12-17

- Render-only workflow run `50032777826` completed successfully for exactly the 18 allowlisted pages; pages 15–17 and 20–23 remained excluded.
- The render receipt confirms source SHA-256 `84040b64bd67391cce4a99ada3021b0ad1a493f9430a666783e463e4632dd6ce85e8`, 25 pages, and 18 page-image hashes.
- Page 18's Extreme equipment list contains a four-speaker Media Display statement. After checking current master rows and exact source/configuration links, nine Expression, Extreme and Journey 4x2 speaker-count observations were imported using retained page-15/16 reviews and the new page-18 visual review.
- Import report: `data/reporting/duster_mini_extreme_4x2_speaker_count_import_20261217_001.json`.
- This closes only that nine-record Expression/Extreme/Journey fact group; the full 460-candidate source-wide reconciliation remains in progress. Do not mark the source complete yet.


## Residual visual review — 2026-12-17

- Reused render artifact from workflow run `50032777826` (artifact `17106240238`); visually reviewed exactly the 18 allowlisted pages: 1–14, 18–19 and 24–25. No text extraction, OCR or additional rendering was performed.
- Durable page-group review: `data/reporting/duster_mini_residual_visual_page_review_20261217_001.json` (460 retained candidate IDs grouped by physical page).
- Page 24 4x2 dimension evidence is already represented by 100 exact observations (10 attributes × 10 source-related 4x2 configurations; IDs 2850–2949). Do not duplicate these rows.
- The 4x4 dimensions on pages 7 and 24 remain explicitly deferred because the brochure has no accepted technical source/configuration links for those exact technical observations. In particular, do not create an inferred 4x4 projection from equipment-only links.
- Page 8's Essential 4-speaker statement is already covered by exact configuration observation ID 6100. Page 18's three-trim speaker-count group was closed by PR #1137.
- Accessory-specific values on page 11 (including 80 kg for the roof carrier) are not vehicle roof-load facts. Page 9 YouClip point counts remain accessory/system context without an existing attribute contract.
- No new master observations were justified by the residual visual reconciliation. Page 12 ADAS descriptions and page 18 Extreme equipment reconcile to existing exact master evidence; all 460 candidates have durable dispositions and explicit technical/accessory deferrals remain recorded.


## Final source-to-master reconciliation — 2026-12-17

- Reconciled all 46 page-12 candidates against `data/master/configuration_attribute_availability.csv` and the existing exact-stock cards. The three Eco-G 120 automatic cards already provide 203 exact equipment observations; generic ADAS descriptions on page 12 do not authorize any additional configuration projection.
- Reconciled all 49 page-18 candidates. The exact Extreme Eco-G 120 automatic stock card already contributes 75 equipment observations; the three-trim speaker-count group was previously closed with nine observations in PR #1137 (IDs 9066–9074).
- No additional master rows were justified. No repeated imports, page rendering, text extraction or OCR.
- The 460 residual candidates now have documented page-level dispositions. Explicit 4x4 technical and accessory/system-context deferrals remain non-imports, not missing vehicle parameters.
- Final reconciliation report: `data/reporting/duster_mini_residual_visual_page_review_20261217_001.json`.
- Package status: complete.
