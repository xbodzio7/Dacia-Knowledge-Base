# DKB Product Closure Plan

**Accepted by the Project Owner:** 2026-12-26  
**Scope reduced by the Project Owner:** 2026-12-29  
**Status:** Active — data completion and product delivery only

## Goal

Finish Dacia Knowledge Base as a reliable, published buyer-facing comparison product. The remaining effort is deliberately limited to four outcomes:

1. Bulk completion of source-confirmed missing data.
2. A working buyer-facing comparison tool.
3. Browser publication of that tool.
4. A stable, validated release.

## Explicit scope exclusions

The project owner has removed these work groups from scope:

- **D — Infrastructure and automation:** no further AE, Ollama, agent, pipeline or general automation expansion unless a narrowly scoped repair is strictly necessary for safe import or publication.
- **R — Additional reporting:** no new reports, report polish, reporting infrastructure or repeated portfolio analyses. Existing evidence and reports may be consulted directly when they help identify/import missing facts.
- **C — Cleanup:** no repository/root cleanup, cosmetic cleanup or unrelated maintenance.

Do not reopen these groups during project closure.

## Execution order

1. **Bulk-complete source-confirmed missing facts** across active configurations. Use retained official Polish price lists and existing source evidence first. Reuse reviewed page artifacts, import specifications and prior analyses; never repeat completed PDF extraction, OCR or rendering. The retained six-family current-cennik evidence currently has no safe non-Jogger import candidate: 2,278 exact-fact ledger entries and all 75 retained catalogue-price facts already match master; remaining named items are semantic ambiguities or source conflicts. Resume data import only when new exact evidence identifies a genuinely missing fact.
2. **Keep the buyer-facing comparator working and accurate.** The current committed page contains 82 active configurations across seven model labels. Make its source-date/snapshot context clear, retain useful filtering and comparison, and show explicit unresolved gaps. Do not add unrelated product features.
3. **Publish the comparator for browser use.** Verify that the intended public Pages address actually serves the current product; do not describe an unpublished page as published.
4. **Create a stable release.** Run only the required validation on the exact release commit and preserve existing repository protections.

## Definition of done

- Active configurations have current source-backed catalogue prices or an explicit unresolved status.
- Purchase-critical technical and equipment facts are source-backed or explicitly unresolved; unsupported values are never inferred.
- Every imported fact retains source identity, date and page/evidence reference.
- A non-technical buyer can compare configurations in a browser without installing Python and can see the data snapshot date and unresolved gaps.
- The comparator is publicly available and the stable release passes the repository's required exact-commit validation.

## Operating constraints

- Data entry and product delivery take priority over planning, reporting, automation and maintenance.
- Use retained evidence; do not repeat completed extraction, OCR, rendering or comparisons.
- Use the latest official Polish price lists first; use other official documents only for suitable missing facts.
- Never invent values, transfer values between variants or infer equipment applicability.
- Never write master data outside the existing protected importer. Each apply still requires explicit approval of the exact package ID and manifest SHA-256.
- Preserve main branch protection and all six required status checks.
- GitHub-first only; no local repository synchronization, terminal/Git Bash, Work, Codex or TinyFish.
