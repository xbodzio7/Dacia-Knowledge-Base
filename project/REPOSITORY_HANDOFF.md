# Repository Handoff Package

## Live update — 2026-12-26 after PR #1276

- PR #1275, containing this handoff package, is merged. PR #1276 is also merged as `847a10f3bff9a3531d302284d0d62db5841ed65a`; it fixes the multiline Python CI matrix parser. Its six required PR checks passed on exact head `a9cf0e402282b5f09d2b9702ac03b198c54214d2`, and the trusted-main workflow-integrity check passed on the merge commit.
- Current `main` checkpoint: `847a10f3bff9a3531d302284d0d62db5841ed65a`. No open PRs were observed at the time of this update. Remaining main Quality jobs were still running; re-check before claiming all post-merge CI has completed.
- Pages audit found an existing generated buyer page (`docs/index.html`), generator (`tools/offer_page.py`) and a CI freshness warning (`.github/workflows/quality.yml`). It is not published: repository metadata says `has_pages=false`, no Pages deployment workflow/configuration was found, and the intended URL is unverified. The page contains 82 active configurations across seven displayed model labels. Duster's original displayed price dates do not surface its separate latest-source confirmation dates. Pages publication remains deferred until exact-fact reconciliation and high-impact data completion.
- Per owner instruction, the third-party rights audit is deferred to the final public-release stage. This does not authorize publication of unverified third-party material before that review.
- Handoff has not been accepted by an incoming executor. The single-writer rule remains active; all branches and pending write/import operations still require a complete owner/status inventory.


**Prepared:** 2026-12-26  
**Repository:** [xbodzio7/Dacia-Knowledge-Base](https://github.com/xbodzio7/Dacia-Knowledge-Base)  
**Canonical branch:** `main`  
**Preparation base:** `1d4e052de68de2eb845c5c198bfdfe7ed2393a3b`  
**Purpose:** Enable a new executor to take over repository work without relying on prior ChatGPT conversations or repeating completed analysis.

## 1. Handoff status

This document is an operational handoff, not a declaration that DKB is finished. The accepted product-closure plan remains active. The incoming executor should continue the remaining work from the canonical state and the ranked tasks below.

At preparation time:
- `main` is at `1d4e052de68de2eb845c5c198bfdfe7ed2393a3b`.
- PR #1272 (accepted product-closure plan and original audit matrix) is merged.
- PR #1274 (buyer-facing website changes) is merged, but current repository metadata reports `has_pages=false`. The Pages API did not provide usable configuration/deployment metadata, and the site has not been verified as published or healthy. Treat https://xbodzio7.github.io/Dacia-Knowledge-Base/ only as the intended URL, not as a confirmed live site.
- PR #1273 (canonical state/continuity refresh) was closed without merging on 2026-12-26 because its documentation/state scope is superseded by this consolidated handoff PR #1275. Its last observed head was `777004a01f207f004dcf6e48eb0aa50049d200dd`; do not reopen or merge it.
- No changes in this handoff package modify master data, source records, import specifications, credentials, workflow permissions or branch protection.

## 2. First actions for the incoming executor

1. Read `project/state.json`. It is canonical and overrides this document if state has advanced.
2. Read `project/PRODUCT_CLOSURE_PLAN.md`, `project/SESSION_CONTINUITY.md`, `project/AUTONOMOUS_MAINTAINER.md`, `project/QUALITY_AND_SOURCE_VALIDATION_PROTOCOL.md`, `project/START_HERE.md`, and `project/reviews/ORIGINAL_AUDIT_FINDINGS_STATUS_20261226.md`.
3. Fetch live GitHub `main`, all open PRs, the exact head/base of each PR, required checks and recent workflow runs. Never rely on the SHAs/statuses in a stale handoff.
4. PR #1273 remains closed without merge. PR #1275 (this handoff package) and PR #1276 (workflow-integrity parser fix) are merged; do not reopen either PR.
5. Run the canonical repository state and report freshness checks using the repository's documented execution path. If local execution is unavailable, use supported trusted-main workflows; do not claim a check ran unless an exact run/result is recorded.
6. Continue the next package from `project/state.json`, not from a guessed task or this prose.

## 3. Accepted product objective and completion criteria

The Project Owner accepted `project/PRODUCT_CLOSURE_PLAN.md` on 2026-12-26. The ordered objective is:
1. Verify all original audit findings against current repository evidence.
2. Reconcile retained exact source facts against current master natural keys without repeating PDF extraction/OCR/rendering.
3. Produce a ranked six-model missing-data backlog and bulk-complete eligible, source-backed facts.
4. Complete only AE capabilities that directly support gap detection, duplicate checks, package preparation and validation.
5. Deliver a browser-based buyer comparator/shortlist with filters, prices, equipment, snapshot date and visible gaps.
6. Prepare a stable release and repeatable update cadence after each new official Polish price list.

Definition of done:
- Each active in-scope configuration has a current source-backed catalogue price or explicit unresolved status.
- Purchase-critical technical facts are source-backed or explicitly classified with a reason.
- Equipment coverage preserves the difference between unknown, unavailable, optional, standard and package-only.
- No unresolved duplicate semantic attributes or duplicate configuration observations.
- Every fact has traceable source identity, date and page/evidence reference.
- A non-technical buyer can compare configurations in a browser without Python and see the snapshot date.
- Updates are repeatable and the exact release commit passes required validation.

## 4. Verified work to reuse — do not repeat

### Current MY26 Polish cenniks
- Six model families in scope: Sandero, Duster, Jogger, Bigster, Spring and Striker.
- All six current source identities have been checked.
- All 51 physical cennik pages already have retained dispositions/evidence.
- The 75 retained exact catalogue-price facts were compared against master and matched 75/75.
- 27 unchanged Duster/Jogger prices have separate latest-source confirmation records; original effective dates/source codes remain intact.
- Jogger 2026-12-08 pages 2–8 were verified text-identical to the previous edition; pages 1 and 9 contain the relevant current-edition delta.
- Bigster pages 2–3 have retained review and no-import dispositions.
- Do not repeat these price checks, page reviews, extraction, OCR, rendering or create duplicate price rows.

### Striker imports already completed
- Page-4 upholstery: 11 `upholstery_variant` values (IDs 9327–9337), protected write-back merged.
- Page-6 drive type: 11 values (IDs 9338–9348; 8 × 4x2, 3 × 4x4), protected write-back merged.
- Page-6 fuel type: 5 `lpg_petrol` values (IDs 9349–9353) for the five mild hybrid-G 140 configurations, protected write-back merged.
- Existing retained page-6/7 technical coverage: 453 scalar observations and 21 bounded ranges. Do not re-parse these pages as new data.
- The 130-candidate Striker task was already triaged; zero importable candidates and zero master mutations. Do not requeue it, regenerate candidates or rerun Ollama.

### Repository/CI improvements
- PR #1256: README/history cleanup, product completion standard and third-party rights policy.
- PR #1271: full Python 3.10 CI lane removed; required `Python 3.10` context remains as a no-op; full CI runs on Python 3.13 and 3.14. Package metadata floor remains a separate compatibility decision.
- PR #1272: accepted product-closure plan and original audit matrix.
- PR #1274: buyer-facing site updates; current API metadata says `has_pages=false`, and no healthy deployment has been verified. Do not claim Pages is enabled or the site is live.

## 5. Immediate work queue — in order

### P0 — Establish a clean transfer baseline
- Verify PR #1273 remains closed as superseded by #1275. Ensure `state.json` and `SESSION_CONTINUITY.md` refer to the current main SHA and actual open PRs.
- Verify canonical state/documentation checks and ensure generated `STATE_SUMMARY.md` is regenerated only by its canonical generator.
- Confirm GitHub Pages deployment is successful and inspect the published site against current source freshness and rights constraints.

### P1 — Exact-fact reconciliation
Existing tool: `tools/official_cennik_current_state_reconciliation.py`; test: `tests/test_official_cennik_current_state_reconciliation.py`.

The existing runner checks source preflight, retained page evidence, six importer contracts and the 75/75 price-only comparison. It is not a full printed-cell or technical/equipment reconciliation. Extend it only from retained structured reports/import specifications and current master natural keys.

Required ledger fields:
- source code, source path, source effective date, archive SHA-256;
- page/evidence reference and retained report/specification ID;
- model, configuration natural key, attribute/field, exact source value/unit;
- master natural-key match count and matched row ID(s);
- disposition: exact match, missing/importable, missing/not comparable, conflict, duplicate, or manual/semantic review;
- input fingerprints and repository main SHA.

Required safeguards:
- fail closed on unknown report schemas and ambiguous mappings;
- count duplicates, missing rows, conflicts and non-machine-comparable facts separately;
- keep explicit semantic deferrals visible;
- status remains `needs_review` until the defined comparison coverage is actually met;
- read-only only; no master writes and no PDF/OCR/rendering.
- Add focused regression tests for every supported report schema and negative cases.

### P2 — Ranked data completion
After P1 establishes trustworthy evidence, rank the six-model backlog by buyer impact: current prices, powertrain/fuel, transmission, drive, consumption, performance, dimensions and equipment. Reuse existing candidate and gap reports; do not create a parallel ledger. Only exact, source-backed missing facts qualify for import. Keep ambiguous facts explicitly deferred.

### P3 — AE only where necessary
The protected import path already exists for configuration values, ranges, prices and equipment availability. The exact package ID and manifest SHA-256 approval gate remains mandatory for every protected apply. AE is not a general semantic extractor; do not claim full autonomy. Do not add a duplicate importer or give untrusted PR code write credentials.

### P4 — Buyer product, rights and release
- Verify live Pages deployment and all public assets.
- Exclude unlicensed Dacia PDFs, logos, photographs and other third-party assets from public distribution unless permission is documented.
- Make the snapshot/effective dates and missing-data warnings explicit.
- Produce a stable versioned release only after data, rights, website and exact-commit validation gates pass.
- Document a simple post-cennik update procedure.

## 6. Known semantic/source deferrals — do not infer

Preserve these as unresolved until exact evidence and a canonical mapping resolve them:
- Striker: Hybrid 150/155 fuel wording “Benzyna + elektryczny”; Hybrid 155 CO₂ applicability; tyre fitment; interior dimensions; trim colours; passenger-seat lumbar adjustment; AFU.
- Duster: 230/260 V source ambiguity.
- Jogger: metallic-paint applicability and four Eco-G 120 automatic elasticity slots.
- Bigster: hill-descent-control and dimension semantics.
- Spring: power/battery and dimension semantics.
- Sandero: injection/LPG-capacity and interior/trim semantics.

The precise current list must be reconciled with the latest retained review reports before changing status. This list is a carry-forward warning, not a substitute for source review.

## 7. Mandatory safety, data and workflow boundaries

- `project/state.json` is canonical. Read live `main` before each continuation.
- GitHub-first is the Project Owner's operating choice. Do not use local repository synchronization, terminal/Git Bash, Work, Codex or TinyFish.
- Never change `main` branch protection or its six required checks:
  - `Python 3.10`
  - `Python 3.13`
  - `Python 3.14`
  - `Package workflow / Windows`
  - `Generated documentation / documentation-baseline --check`
  - `Repository state / project-state --check`
- Auto-squash only when all six checks pass on the exact current PR head, PR is current/zero commits behind, mergeable and clean; re-fetch immediately before merge and use expected-head protection. Repository-level `allow_auto_merge=true` is intentional and must remain aligned with the accepted automatic-merge policy.
- Never write master data except through the existing protected importer after explicit approval for the exact package ID and manifest SHA-256.
- Never execute PR-controlled code with write credentials. Do not use `pull_request_target` as a workaround.
- Never request private keys, tokens, passwords or secrets in chat. Do not expand App permissions without explicit owner approval.
- Local Ollama, if used by the existing workflow, must remain loopback-only and credential-free.
- Do not repeat valid PDF extraction, OCR, rendering, candidate generation, triage or analysis.
- Do not infer values, transfer values between variants, or turn unknown into unavailable.
- Use current official Polish price lists first; earlier editions are historical context, not blockers.
- If blocked by a real owner/policy/authentication decision, stop with exact evidence, required action, consequences and resume point. Continue independent safe work.

## 8. Repository map and governing documents

- `data/master/`: canonical normalized CSV data.
- `data/source_intake/`: source registry, priority and retained source receipts.
- `PDF/Cenniki/`, `PDF/Broszury/`: archived source documents; preserve rights boundaries.
- `data/reporting/`: structured evidence and report outputs; maintain `report_registry.json`.
- `tools/`: CLI, importers, reconciliation and validation.
- `tests/`: automated tests and data-contract checks.
- `.github/workflows/`: CI, package generation, AE and protected write-back.
- `project/`: canonical state, plans, standards and handoff documentation.

Start with:
1. `project/state.json`
2. `project/PRODUCT_CLOSURE_PLAN.md`
3. `project/SESSION_CONTINUITY.md`
4. `project/AUTONOMOUS_MAINTAINER.md`
5. `project/QUALITY_AND_SOURCE_VALIDATION_PROTOCOL.md`
6. `project/REPORT_FRESHNESS_STANDARD.md`
7. `project/DATA_COMPLETION_ACCELERATION.md`
8. `project/SOURCE_ASSIMILATION_STANDARD.md`
9. `data/source_intake/official_cennik_source_priority_20261215.json`
10. `project/reviews/ORIGINAL_AUDIT_FINDINGS_STATUS_20261226.md`

## 9. Handoff acceptance checklist

The transfer is operationally complete when:
- [ ] This handoff document is merged to `main`.
- [ ] `state.json` and `SESSION_CONTINUITY.md` point to the current main and next action.
- [ ] No stale/open PR is mistaken for merged work; every open PR has an owner and next step.
- [ ] The incoming executor can identify canonical data, source evidence, import gates and required checks from repository docs alone.
- [ ] The incoming executor confirms access to the repository and required read/write permissions without sharing secrets.
- [ ] The first resumed product task is the read-only exact-fact reconciliation using retained reports/import specs only; Pages publication follows data reconciliation and high-impact data completion.
- [ ] No completed extraction/import/review is scheduled for repetition.

**Owner handoff note:** Merging this package alone does not transfer repository responsibility. Transfer is complete only after the handoff package is merged, every open PR/branch/workflow/write-import operation and its owner is accounted for, exact `main` SHA and next task are recorded, the incoming executor confirms repository access/permissions and accepts that exact starting point, and the outgoing executor stops all writes. Until that explicit acceptance is recorded, the current executor remains the sole repository writer.
