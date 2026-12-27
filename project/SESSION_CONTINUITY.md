# DKB session continuity — 2026-12-27

## Canonical state
- Repository: `xbodzio7/Dacia-Knowledge-Base`, GitHub-first.
- Latest main checkpoint: `263b0e9b314965526ebaea46a7db60c2a9dc1971` (PR #1311 merged; six required checks passed on the exact merge commit).
- Retained historical continuity anchors: workflow run `48153554705`; commit `c82ea20af6236c4fa34b5fd1ca2c07b3f6b6bb93`.
- `project/state.json` is the canonical task selector. Resume its one active `next_package`; do not restart completed work.

## Operating priority
1. Simplify the work and complete missing data in bulk as quickly as possible.
2. Reuse existing source evidence, analyses and imports. Never repeat completed PDF extraction, OCR, rendering or comparisons.
3. Defer minor/non-blocking defects until the bulk data-completion pass is finished.
4. Fix immediately only blockers to safe data entry or threats to master-data/repository integrity.
5. Measure progress by source-backed data added and product completion, not report or workflow count.

## Latest verified checkpoint
- PR #1310 merged to main as `3e49663867f45a9a1cf40f08618999a0469bbf72`; exact-head Quality run #52152457354 passed and all six required PR checks passed.
- The six-family current-cennik refresh is complete within its retained-evidence scope.
- The Jogger page-14–17 residual task is complete with no additional master rows. The 134 reported feature fragments are not 134 missing facts. Current Jogger catalogue has 13 active configurations; the two new Expression Eco-G 120 automatic configurations have 119/119 applicable slots present in the defined current-cennik equipment contract, with one five-seat third-row window slot not applicable. No PDF operations or master writes.

## One active task — approved, awaiting read-only staging
Package: `jogger_expression_ecog120_automatic_elasticity_20261227_001`.

Four exact missing observations have been identified from retained official Jogger brochure page 19:
- Expression 5-seat, LPG: 8.3 s, fourth gear.
- Expression 5-seat, petrol: 9.2 s, fourth gear.
- Expression 7-seat, LPG: 8.7 s, fourth gear.
- Expression 7-seat, petrol: 9.5 s, fourth gear.

The retained page-19 header explicitly says `Eco-G 120 auto`; fuel subcolumns are LPG/Benzyna and rows distinguish five-/seven-seat versions. This is a direct powertrain/fuel/seat match, not a transfer from Eco-G manual, TCe or Hybrid. Existing current completeness evidence identifies exactly these four slots as missing.

Source:
- `PDF/Broszury/DACIA JOGGER broszura 20251217.pdf`
- SHA-256: `eb4d44436c314d7e38d018af68e7475f03122a27f1e3f30e768f60432d338dd6`
- Reuse `data/reporting/official_dacia_pdf_candidate_ledger.json` and `data/reporting/jogger_technical_page19_reviewed_fact_reconciliation.json`; do not re-extract or render the PDF.

Package evidence/spec were merged in PR #1311. The separate policy branch `policy/official-brochure-import-source-root-20261227` now contains the narrowly scoped allowlist change, a regression test for exact registered-source identity/path/SHA-256, and the restored `import-plan.json`.

## Owner approval received — trusted source-path allowlist

- The owner explicitly authorized all necessary approvals to continue on 2026-12-27.
- PR #1311 merged as `263b0e9b314965526ebaea46a7db60c2a9dc1971`; all six required checks passed on that exact merge commit. It contains no master-data writes.
- The policy branch adds `PDF/Broszury/` to the trusted source roots and, specifically for that root, validates exactly one active `data/master/sources.csv` record matching source code, `brochure_pdf`, Dacia, PL, exact path and SHA-256. A regression test covers the registered brochure path and source identity. Existing source SHA-256 validation remains in force.
- The package-scoped `import-plan.json` is present; the committed `import-manifest.json` was removed so the staging builder can generate the manifest deterministically without overwriting. This branch does not execute importer apply and does not change master data.
- After this policy PR passes all six exact-head checks and merges, run disposable plan-only staging and record the generated manifest SHA-256.
- **Master-data apply is still gated:** obtain explicit approval naming both `jogger_expression_ecog120_automatic_elasticity_20261227_001` and the exact generated manifest SHA-256. The general approval above does not replace that exact-hash confirmation.

- PR #1312 contains the narrow source-root validator, regression test, restored `import-plan.json` and exact deterministic `import-manifest.json`; exact manifest SHA-256: `22be49fd28c3f604357b987bf45cac2899719e0571514df302e8470912d2cba1`.
- Read-only staging run #52187225879 passed for exactly four missing rows (0 existing); artifact #18007071244. The builder generated the manifest from the package plan; SHA-256 `22be49fd28c3f604357b987bf45cac2899719e0571514df302e8470912d2cba1`. Master CSV SHA-256 before/after is unchanged: `7315fe6616ae0848861ed535a811f792d7130d6d6127a4576f8fb54463041624`.
- The generic owner approval authorized the allowlist extension and continuation, not protected apply. After PR #1312 merges, exact apply approval must be `APPLY:jogger_expression_ecog120_automatic_elasticity_20261227_001:22be49fd28c3f604357b987bf45cac2899719e0571514df302e8470912d2cba1`.

## Guardrails
- Preserve `main` protection and its six required checks; squash auto-merge only after exact-head PASS.
- No local repository sync, terminal/Git Bash, Work, Codex or TinyFish.
- Never write master data outside the existing protected importer and exact package/manifest approval.
- Do not revisit completed Striker imports, Jogger pages 14–17, already populated page-19 observations, the 2,278-fact ledger or the 75-price comparison.
