# DKB Product Closure Plan

**Accepted by the Project Owner:** 2026-12-26  
**Status:** Active — durable project direction  
**Purpose:** Finish DKB as a reliable buyer-facing product. Prioritize data completeness, evidence integrity and usability over new infrastructure.

## Ordered execution plan

1. **Verify the original audit findings.** Check each finding against live repository evidence and record: finding, current status, evidence/commit, remaining action. Reuse completed work; do not repeat it. PR #1256 shortened README, moved history to CHANGELOG/project documentation, added product-completion criteria and clarified third-party source-material rights. PR #1271 removed full Python 3.10 CI execution while retaining its required status context as a no-op; full CI remains on Python 3.13 and 3.14. Verify rather than assume that count consistency, stale descriptions, root-directory cleanup and config-driven batch review are fully resolved.
2. **Create one truthful exact-fact reconciliation.** Compare exact machine-readable facts retained in source-specific reports/import specifications against current master natural keys. Include source identity and archive SHA-256, page/evidence reference, current main SHA, master-input fingerprints, duplicate/missing/conflict counts and named semantic deferrals. Mark evidence that has no exact row-level ledger as not machine-comparable/manual review. Keep status `needs_review` while printed-cell coverage or semantic questions remain unresolved. Never rerun PDF extraction, OCR or rendering to recreate evidence that already exists.
3. **Rank and bulk-complete real data gaps.** Assess Sandero, Duster, Jogger, Bigster, Spring and Striker together. Rank missing data by buyer impact, beginning with current catalogue prices, powertrain/fuel, transmission, drive, consumption, performance, dimensions and equipment. Use the latest official Polish price lists first; use brochures only for suitable fields absent from cenniks; use the configurator only when no suitable official document exists. Never infer values or transfer them between variants.
4. **Finish only necessary AE automation.** AE should identify eligible gaps, detect duplicates, prepare source-backed import packages and validate them. Reuse the existing protected importer/write-back. A master-data write still requires explicit owner approval for the exact package ID and manifest SHA-256. Do not build a duplicate importer or bypass the approval gate.
5. **Publish the buyer-facing browser product.** After the data audit and high-impact completion, publish a GitHub Pages shortlist/comparator with filters, prices, equipment, a visible data snapshot date and explicit warnings/unresolved gaps. A buyer must not need Python.
6. **Release and maintain.** Publish a stable final version after exact-commit validation. Establish a simple repeatable update cycle after each new official Polish price list, retaining historical editions for price/change analysis.

## Definition of done

- Every in-scope active configuration has a current source-backed catalogue price or an explicit unresolved status.
- Purchase-critical technical facts are source-backed or explicitly classified with a reason.
- Equipment coverage reflects source statements; unknown is never silently converted to unavailable.
- No unresolved duplicate semantic attributes or duplicate configuration observations remain.
- Every fact has traceable source identity, date and page/evidence reference.
- A non-technical buyer can filter and compare configurations in a browser without installing Python and can see the data snapshot date.
- Updates are repeatable and the exact release commit passes required validation.

## Operating constraints

- Do not repeat verified extraction, OCR, rendering, candidate generation, triage or analysis.
- Do not expand general-purpose tooling unless it directly removes a demonstrated blocker to this plan or prevents a material data-integrity failure.
- Preserve semantic/source conflicts as explicit deferrals; do not invent facts.
- GitHub-first only: no local repository synchronization, terminal/Git Bash, Work, Codex or TinyFish.
- Do not change `main` branch protection or the six required status checks.
- Do not write master data outside the existing protected importer. Exact package ID and manifest SHA-256 approval is required for every protected apply.
- Keep `project/state.json` canonical and update it together with this checkpoint after material progress.
