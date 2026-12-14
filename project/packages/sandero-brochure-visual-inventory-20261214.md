# Sandero Brochure Remaining Rendered-Page Inventory and Source-to-Master Closure

- Package ID: `sandero_brochure_visual_inventory_and_source_to_master_reconciliation_20261214_001`
- Kind: source brochure assimilation
- Status: planned
- Selected: 2026-12-14
- Source: `src_pl_sandero_brochure_20260202`
- PDF: `PDF/Broszury/DACIA SANDERO broszura 20260202.pdf`
- Source SHA-256: `adee5017a405a22dffaca0555b47b84b718f2166534652c9863ba2f97f325f97`
- Pages: 21
- Master data changes at selection: none

## Purpose

Complete remaining rendered-page evidence and source-to-master classification for the official Polish Sandero hatchback brochure dated 2026-02-02. The full text inventory exists, but the source audit explicitly says rendered visual review is incomplete. Finish this evidence boundary without repeating completed page reviews or the 12 observations imported in PR #1049/#1052.

## Existing evidence to reuse

- `project/source-audit/sandero-brochure-20260202-audit.md` — full 21-page text inventory and known source conflicts.
- `data/reporting/sandero_brochure_gap_closure_20261212_001.json` — 12 accepted observations (IDs 9054-9065), five import specs, explicit review of printed pages 7, 13, 14, 17 and 18.
- `data/reporting/sandero_brochure_page17_current_main_reconciliation_20261102.json` — page 17 reconciliation; reuse.
- Existing page 18/19 candidate chunks and ambiguity receipts — reuse; do not repeat their candidate inventories.
- Existing candidate ledger entries — candidate presence is not a semantic-review receipt.

## Exact scope and no-repeat boundary

All 21 pages are in scope for page-evidence inventory reconciliation. Before any new render or visual inspection, enumerate exact page-level text/render/review receipts and their source/output hashes. Reuse every valid retained artifact. Newly process only page indices for which no valid output/review evidence exists; do not guess those indices from a missing candidate or a legacy summary.

Closed work excluded from repetition:
- 12 observations IDs 9054-9065 and five import specifications from PR #1049/#1052.
- Page 17 reconciliation.
- Existing page 18/19 candidate chunks and ambiguity dispositions.
- Any page with a valid retained render/review output and exact source identity.
- Existing cennik/configurator evidence and stronger dated values.

## Acceptance criteria

1. Produce a complete 1..21 page inventory of retained text, render and semantic-review evidence, with source identity and per-page output hashes where available.
2. Reuse valid extraction/render outputs; operate only on pages with missing or invalid evidence, recording commands, tool versions, source SHA, page index and output SHA-256.
3. Classify every page and material source fact as exact existing coverage, exact new import candidate, corroboration, context-only, conflict, accessory/option-only or unresolved.
4. Reconcile against current source-linked configurations, master values/availability and stronger dated official cenniki/configurator documents.
5. Preserve TCe 100 power, gearbox wording, width semantics, country-placeholder WLTP, under-floor 78 l storage, accessory and optional Media Nav boundaries; no inference.
6. Import only exact independently verified gaps. If none remain, close review-only with zero master mutation.
7. Do not mark the source fully assimilated until every page and material fact is classified.

## Deferred sources

Duster Mini is the next source-wide candidate (25 pages; reuse pages 15-17 and 20-23). Jogger follows (23 pages; reuse pages 19-21). Bigster, Spring and Stepway are closed for current brochure assimilation with explicit deferrals.


## Execution readiness checkpoint — 2026-12-14

The current-main Git tree and retained GitHub Actions artifact catalog were checked for source-specific Sandero hatchback rendered-page outputs. No retained Sandero page-render manifest or artifact was found. The source audit records successful visual inspection of representative content-heavy pages, but it does not enumerate their exact physical page indices. The Stepway inventory artifact/report belongs to a different PDF and is not transferable evidence.

**Safety decision:** do not infer the previously inspected pages from narrative labels, do not render all 21 pages as a shortcut, and do not start a new visual review until the exact prior page indices have been recovered from historical Sandero review records. Existing text extraction and completed page-specific semantic/import work remain reusable. The 12 observations IDs 9054–9065, page 17 reconciliation and existing page 18/19 dispositions remain closed.

Next action: inspect historical Sandero source-review PRs, commits and workflow records for exact page-level visual-review scope. If exact indices cannot be recovered, record that uncertainty explicitly and design a bounded, review-only recovery that does not repeat known completed work.
