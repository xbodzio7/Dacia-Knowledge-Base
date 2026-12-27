# DKB session continuity — 2026-12-27

## Canonical state
- Repository: `xbodzio7/Dacia-Knowledge-Base`, GitHub-first.
- Current main at the latest completed data refresh: `855aceddfa62a08526944bee4e7eace8b9df1982`.
- `project/state.json` is the canonical task selector. Resume its one active `next_package`; do not start parallel tasks.

## Operating priority
1. Simplify the work and complete missing data as quickly and in bulk as possible.
2. Reuse existing source evidence, analyses and imports. Never repeat completed PDF extraction, OCR, rendering or comparisons.
3. Defer minor/non-blocking defects and semantic questions until after the bulk data-completion pass.
4. Fix immediately only blockers to safe data entry or threats to master-data/repository integrity.
5. Measure progress by source-backed data added and product completion, not reports or workflow count.

## Latest verified checkpoint

## Latest completed task
Six-family current Polish MY26 cennik reconciliation is complete within its retained-evidence scope.
- PR #1308 merged: generator dependency declarations corrected.
- PR #1309 merged: refreshed six-family current-cennik report.
- Main report merge: `855aceddfa62a08526944bee4e7eace8b9df1982`.
- Exact-head Quality run #52147828029: PASS.
- Six current sources, 51 pages with retained evidence, 243 validated input fingerprints.
- Reused 2,278/2,278 exact-fact ledger entries already_correct and 75/75 catalogue-price matches.
- No master-data writes and no PDF operations.
- Six semantic/source questions remain explicitly deferred and non-blocking. This is not a new independent cell-by-cell audit of every printed cennik fact.

## One active task — resume this
Package: `jogger_brochure_pages14_17_equipment_crosswalk_20261227_001`.

Use the retained Jogger brochure (2025-12-17), not a new extraction:
- Source: `PDF/Broszury/DACIA JOGGER broszura 20251217.pdf`.
- Source SHA-256: `eb4d44436c314d7e38d018af68e7475f03122a27f1e3f30e768f60432d338dd6`.
- Candidate ledger: `data/reporting/official_dacia_pdf_candidate_ledger.json`.
- Prior residual report: `data/reporting/jogger_brochure_residual_reconciliation_20261218_001.json`.
- Prior page 14–18/22–23 reconciliation: `data/reporting/jogger_brochure_pages14_18_22_23_reconciliation_20261218_001.json`.
- Scope: 22 exact active Jogger configurations.
- Prior report counts 134 residual candidate fragments on pages 14–17. The raw ledger filter returns 189 rows including headings/unclassified/layout fragments; these are not 189 missing data points.
- Already completed: 22 `steering_type` observations imported; prior work also covers USB-C counts, wireless charging, front 12 V socket, third-row folding, cargo-cover statuses, spare-wheel optionality, roof rails and modular roof rails. Reuse those findings; do not repeat them.
- Remaining: crosswalk the residual page 14–17 feature candidates against current Jogger configuration availability and canonical attributes. Classify already present, duplicate, non-import, or genuinely missing. Bulk-stage only exact source-backed missing facts.
- Page 18 accessory-only facts and pages 19–23 reviews are excluded from re-review.

## Current PR for state/continuity
- PR #1310: `Prioritize bulk data completion after cennik reconciliation`.
- It updates only `project/state.json` and `project/SESSION_CONTINUITY.md`; no master data is changed.
- Exact-head checks are being rerun after aligning the state transition and generated summary.

## Guardrails
- Preserve `main` protection and its six required checks; squash auto-merge only after exact-head PASS.
- No local repository sync, terminal/Git Bash, Work, Codex or TinyFish.
- Never write master data outside the existing protected importer and exact package/manifest approval.
- Do not revisit completed Striker imports, Jogger pages 18–23, the 2,278-fact ledger or the 75-price comparison.
- Historical CI compatibility anchor: workflow run `48153554705`; historical baseline commit `c82ea20af6236c4fa34b5fd1ca2c07b3f6b6bb93`.
