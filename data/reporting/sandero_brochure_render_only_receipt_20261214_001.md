# Sandero brochure render-only receipt and visual inventory

- **Package:** `sandero_brochure_visual_inventory_and_source_to_master_reconciliation_20261214_001`
- **Source code:** `src_pl_sandero_brochure_20260202`
- **Source:** `PDF/Broszury/DACIA SANDERO broszura 20260202.pdf`
- **Source SHA-256:** `adee5017a405a22dffaca0555b47b84b718f2166534652c9863ba2f97f325f97`
- **Source pages:** 21
- **Operation:** render-only; no text extraction and no OCR
- **Workflow:** [run #49357596162](https://github.com/xbodzio7/Dacia-Knowledge-Base/actions/runs/49357596162)
- **Artifact:** `sandero-brochure-render-only-49357596162` (ID `16794175734`)
- **Artifact ZIP:** 37,360,804 bytes; SHA-256 `a6edb94a045de5491ffb6effb1231ce9021cf0671d143c5790b9ed9a4b053b52`
- **Artifact digest from GitHub:** `sha256:a6edb94a045de5491ffb6effb1231ce9021cf0671d143c5790b9ed9a4b053b52`
- **Manifest SHA-256:** `50e736c2e8fac966ab2638d4db9532287e4413fe1857cb442ac4d4fc2252e5ef`
- **Renderer:** `pdftoppm 24.02.0`, 120 DPI
- **Runtime:** GitHub Actions Linux; Python 3.12.3; main SHA `7b849de5eb5f7509f6eafab83ff1a923125013b0`
- **Artifact retention:** expires `2027-01-13T18:15:21Z`. The report retains manifest and image hashes, but not the image bytes in Git; re-hashing the images after artifact expiry will no longer be possible unless the artifact is separately retained.

## Operation result

The render job completed successfully. It rendered exactly 14 physical PDF pages: **1–7, 11–15, 20–21**. All 14 PNG outputs are present in the artifact and each has a SHA-256 recorded in `render-manifest.json`. The source identity and expected 21-page count matched the fixed workflow contract.

No PDF text extraction, OCR, master-data mutation, import specification, or accepted observation was created by this operation.

## Page-level visual inventory

The following is a visual classification of the newly rendered physical pages. It is not a new factual import; textual facts are retained only as candidate evidence or context.

| Physical page | Visual content observed | Classification / disposition |
|---:|---|---|
| 1 | Sandero cover image and title | Cover/context; no master-data action. |
| 2 | Brand/vehicle introductory page and vehicle image | Marketing/context; no master-data action. |
| 3 | Interactive contents/menu | Navigation only; no master-data action. |
| 4 | Exterior styling, front/rear lighting and wheel imagery | Styling/visual evidence. Equipment claims require configuration-specific corroboration; no import. |
| 5 | Eco-G 120 and TCe 100 powertrain narrative | Historical/marketing powertrain evidence only. Claims about dual transmission, combined range and CO2 are not promoted over dated Polish price-list/configuration evidence. Existing source conflict dispositions remain in force. |
| 6 | Interior, 7-inch driver display, 10-inch multimedia screen, smartphone charging and driving-assistance imagery | Multimedia/comfort visual evidence. Existing configuration-specific records are not reopened; no import. |
| 7 | Cabin storage, YouClip, seating and boot imagery | Interior/space context. The 5-seat and boot-capacity evidence is already represented; no duplicate import. |
| 11 | Equipment/colour navigation page | Navigation only; no master-data action. |
| 12 | Seven exterior paint swatches and corresponding vehicle images | Source-specific colour catalogue. Does not establish trim/option applicability or surcharge; do not import as generic equipment or price evidence. |
| 13 | Essential trim equipment list and cabin images | Trim-level equipment evidence. Overlaps existing configuration evidence; no new observation/import from visual review alone. |
| 14 | Expression trim additions, multimedia and option descriptions | Trim-level equipment/option evidence. Existing configuration-specific sources remain authoritative; no duplicate import. |
| 15 | Journey trim additions and optional packages | Trim-level equipment/option evidence. Preserve applicability caveats; no duplicate import. |
| 20 | Dimension diagrams, seating geometry and luggage-compartment table | Visual dimension/capacity evidence. The 78 l under-floor compartment value remains deferred: no dedicated attribute and no established configuration boundary. Conflicting width semantics remain source-specific; no blanket correction. |
| 21 | Back-cover vehicle image and publication material | Publication/context; no master-data action. |

## Explicitly excluded pages and no-repeat boundary

- Physical pages **16–19** were excluded from this operation because historical audit evidence identifies the engine/technical table, equipment matrices and dimension drawing as previously visually reviewed. Their prior review and existing semantic/import dispositions are not repeated here.
- Physical pages **8–10** were excluded conservatively by the fixed workflow because the historical visual-review record mentions multimedia/safety illustrations without a reliable physical-page mapping. This report does not claim those pages were newly visually reviewed.
- Existing accepted observations **9054–9065**, their five import specifications, exact prior page facts, page-17 reconciliation and page-18/19 dispositions remain closed and were not repeated.
- The physical-page numbering in this receipt refers to the PDF file index (1-based), not the brochure's printed section numbers.

## Image output integrity

The manifest contains the complete 14-entry mapping from physical page to PNG path, byte size and SHA-256. The ZIP digest and manifest digest above identify the exact retained artifact and its manifest. The render operation's success is independently visible in the workflow run and artifact metadata.

## Closure decision

This render operation is **complete and validated**. The broader brochure source remains **partial_review**, not fully assimilated: pages 8–10 still lack a defensible retained visual-review receipt, and source-to-master reconciliation/attribute-model decisions remain open. No new master-data values are justified by this visual inventory alone. Continue from existing source evidence; do not repeat any of the closed observations or prior reviewed pages.
