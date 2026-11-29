# Session Continuity and Fast Resume

**Project:** Dacia Knowledge Base (DKB)  
**Status:** Mandatory  
**Authority:** `project/state.json` remains the canonical project/package selector.

## 1. Purpose

A new chat started with **“kontynuuj”** is a continuation request, not a request to repeat the complete project audit. Resume from the last durable checkpoint and verify only facts that may have changed.

Conversation memory and summaries may help locate the checkpoint, but they never override GitHub or repository evidence.

## 2. Fast-resume procedure

At the beginning of every continuation:

1. Identify the repository and its default branch from the connected GitHub repository.
2. Read the current `project/state.json` from the default branch. Record its package IDs and execution/autonomy policies.
3. Read this file's **Latest durable checkpoint** below.
4. Verify the current default-branch SHA, the checkpoint's active PR/branch (if any), and the exact PR head/base SHAs. Read current PR state and check conclusions for that exact head.
5. Compare the current remote state with the checkpoint. Inspect only commits, changed files, merges, PR updates and check runs newer than the checkpoint or directly relevant to its active task.
6. If the checkpoint is valid and no material drift or blocker is found, continue directly with its **Next action**. Do not repeat completed analysis, source extraction, tests or audits.
7. Update the checkpoint after each meaningful completed step, PR/CI transition, merge, blocker, or session boundary.

The checkpoint is an operational resume pointer, not a second source of truth. If it disagrees with `state.json`, GitHub, a merged PR or source evidence, the authoritative evidence wins and the checkpoint is repaired before work continues.

## 3. What counts as a valid checkpoint

A checkpoint is usable when it identifies:

- last verified default-branch SHA and verification time;
- canonical current/next package IDs from `state.json`;
- last completed logical step and its durable GitHub location;
- active branch and PR number, exact head SHA and base SHA, if applicable;
- required CI checks and their conclusions on that exact head;
- the single next actionable task;
- unresolved blockers, decisions or owner actions;
- relevant source/report/manifest paths needed for that next task.

Do not mark work complete because it was discussed, generated in an ephemeral session, or merely committed to an unmerged branch. State whether it is drafted, committed, in a PR, merged, validated or blocked.

## 4. Triggers for a deeper recovery or full audit

Do not perform a full startup audit by default. Escalate only when one or more of these conditions applies:

- the checkpoint is missing, malformed, too old to establish a safe resume point, or cannot be reconciled;
- the canonical package selector, generated state summary, report registry, manifest or source registry conflicts with GitHub evidence;
- the default branch or active PR head moved in a way that changes the task's scope or dependencies;
- a PR was merged, closed, retargeted, rebased, conflicted, or its required checks changed;
- a relevant required CI check failed, is missing, or belongs to a different SHA;
- source identity, source bytes, provenance, configuration scope or prior-import status is uncertain;
- a new task touches architecture, schema, CI, repository governance, branch protection, credentials or another high-risk boundary;
- the execution environment or permissions materially changed;
- evidence suggests duplicate work, regression, data loss or an unrecorded external action.

Escalation is scope-limited: inspect the governing documents and artifacts for the affected area, not every project document automatically.

## 5. Validation without repeating work

- Reuse a passing check only when it belongs to the exact unchanged commit SHA and the check's inputs have not changed.
- Any commit/head change invalidates exact-head CI evidence for that new head.
- Do not rerun tests merely because a new chat started.
- When local execution is unavailable or disallowed, do not request local terminal/Git Bash steps. Use the repository's approved GitHub Actions/remote validation path when available.
- If remote validation cannot be started or inspected, record the exact missing capability and stop only the affected validation-dependent action. Never claim a test passed without evidence.
- Keep all six required `main` protection checks and existing merge gates unchanged. Never bypass checks or alter branch protection as a shortcut.

## 6. Checkpoint maintenance

Update **Latest durable checkpoint** below:

- after a logical task is completed;
- after creating/updating a branch or PR;
- when CI changes from pending to a conclusion, or a failure is diagnosed;
- immediately after a merge or other repository-state transition;
- before stopping at an `ACTION_REQUIRED` boundary or ending a work session.

Write concise facts and exact identifiers. Keep historical detail in commits, PRs and reports; the checkpoint should contain only enough information to resume safely. Never copy a guessed SHA or stale package pointer into it.

## 7. Latest durable checkpoint

**Snapshot date:** 2026-11-29  
**Repository:** `xbodzio7/Dacia-Knowledge-Base`  
**Last verified default-branch SHA:** `c59e0733d26e7982e10a4266012b4b71a1f9098c`  
**Last merged work:** PR #938 — refreshed this durable continuation checkpoint after PR #937. Merged 2026-11-29 as `c59e0733d26e7982e10a4266012b4b71a1f9098c`. Its Quality matrix (Python 3.10/3.13/3.14 and Windows package workflow), `project-state --check` and `documentation-baseline --check` all passed on exact PR head `62d0f93d2bcf37e04cc16156fac3b1545cf0e5e9`.

**Active PR:** #939, branch `ci/price-history-legacy-report-freshness-20261129`, base SHA `c59e0733d26e7982e10a4266012b4b71a1f9098c`. It adds read-only CI freshness checks for Bigster, Duster and Jogger price-history reports and documents their current provenance limitation. The initial head `b400e6242ba2a42c6f00daa511a23db4baa4deb6` passed Repository Baselines but Quality failed on Python 3.14 because `tools/duster_catalogue_price_history.py --check` reports `JSON history report is missing or stale`. Bigster check passed; Jogger check was skipped after the earlier failure. This is a real tracked-output/generator mismatch, not an environment failure. Keep PR #939 open; do not merge until the Duster report is correctly regenerated from its canonical generator and all six required checks pass on the final exact head.

**Canonical package state last read from main:** phase `Dacia Official Brochure Assimilation`; current package `sandero_stepway_page20_exterior_dimension_semantic_crosswalk_import_20261126` (`complete`); next package `sandero_stepway_full_brochure_source_to_master_reconciliation_20261126_001` (`planned`). The 15 page-20 observations for five exact Eco-G 120 configurations are canonical. PR #937 is a reporting publication and does not change the canonical source/master package state.

**Current next package:** Sandero Stepway Remaining Brochure Source-to-Master Reconciliation  
- Source: `PDF/Broszury/DACIA SANDERO STEPWAY broszura 20260202.pdf`  
- Source ID: `src_pl_sandero_stepway_brochure_20260202`; SHA-256 `800e6e6df78e55e9fd3ac270dd5df26447c82830c92ced112ee83c3b44595d48`; 21 pages.  
- Inventory report: `data/reporting/sandero_stepway_full_brochure_inventory_review_20261126.json` (706 candidates; 440 new-scope candidates; 266 candidates on pages 17–19 are explicitly covered by prior reviews and must not be repeated).  
- Reuse existing page-17 technical review and max-power-RPM closure; page-18 ambiguity review and three unresolved chunks; page-19 two unresolved chunks; page-20 cargo and dimension receipts. Do not duplicate the 15 page-20 imports or already represented cargo/dimension observations.  
- Residual review scope is pages 2, 4, 6–10, 12 and 16, plus cross-page consistency. Pages 3 and 11 are navigation; page 21 is legal/publishing material; page 5 is cross-reference to page 17.  
- Preserve the page-13/page-18 roof-rail conflict: do not import the page-13 wording as proof of modular rails in Essential. Preserve the unresolved 1853 mm width/mirror-state question from page 20; do not infer a meaning.  
- Distinguish descriptive marketing statements, equipment facts, paint names/footnotes, accessory compatibility and exact grade/configuration applicability. Do not infer price surcharges or applicability from brochure omission.  
- No import is authorized until each candidate is reconciled against current master data and exact source evidence, with explicit dispositions and independent source-page verification.

**Open historical PRs reviewed for overlap:** #634 is a draft about 315 technical candidates from a separate 2026-08-09 full-modal capture; #673/#675 are Sandero Hybrid 155 configurator evidence; #754 is Bigster brochure work. They are not the active Stepway February-brochure package and must not be merged or treated as completion evidence for it. Re-check current heads and changed paths if any become relevant.

**Last completed task:** publish and verify Sandero/Sandero Stepway catalogue-price history (PR #937), then refresh this continuation checkpoint (PR #938); both are merged.  
**Next action:** resolve PR #939's Duster report freshness failure without weakening the check. The canonical generator writes `reports/price_history/duster_catalogue_price_history_2026.json` and `.md`. Its `--check` first fails the JSON byte-equality comparison: only the `scope.limitations` sentence differs (`No duplicate 2026-11-02 catalogue price observations were created; current values are source-review confirmations.` is expected; the tracked JSON adds `in this derived report are explicit`). Per-event `notes` match. Regenerate the paired JSON/Markdown outputs only through the approved canonical generator when the data-analysis restriction is no longer active, review the complete diff, then rerun the six required checks on the final exact PR head. Do not patch the generated JSON manually or weaken/skip the check. Afterward resume the Stepway February-brochure residual package from `project/state.json`, reusing the 706-candidate inventory and prior evidence without repeating completed page-17–20 work. Practical residual candidates from the inventory are pages 2, 4, 6–10, 12 and 16 plus cross-page consistency; page 13/18 roof-rail conflict remains open. Do not import without exact source-page verification and duplicate checks.
**Execution constraints:** GitHub-first only; no local repository synchronization, Git Bash, terminal, Work/Codex or TinyFish; do not change `main` branch protection; preserve exact-head six-check validation and merge gates. Data-analysis functionality is temporarily unavailable; do not claim new PDF rendering, extraction, calculations or byte-level artifact verification until that capability is available again.

## 8. Required behavior for the literal command “kontynuuj”

Treat the one-word command as:

> Resume from the latest durable checkpoint. Verify current GitHub state and only the changes since that checkpoint. If valid, perform the next action without repeating completed analysis or asking the owner to restate known constraints. Update the checkpoint as work progresses.

It does not mean “skip validation”; it means “do not repeat validation whose exact evidence remains valid.”

## Generated-report freshness work — 2026-11-28

- PR #922 was merged into main as commit `a7652798e3ec257f4c48d5703bdeda76ff19ffb1`; its 15 Sandero Stepway exterior-dimension observations are now canonical.
- The report-freshness implementation and missing-data report registration are being carried forward from PR #929 onto this updated main baseline. The consolidated change includes constrained dynamic report-input globs, a fingerprinted provenance sidecar, bounded `--reports-only` regeneration and read-only `--check` behavior.
- A stale-branch test failure was corrected: deterministic regeneration may legitimately leave one or more allowlisted outputs byte-identical. The regression now requires at least one output change and rejects any changed path outside the three declared report outputs.
- CI must regenerate the missing-data report and its metadata sidecar **before** report-impact and report-freshness validation, because the merged Stepway import changes fingerprinted inputs. The workflow step is ordered accordingly.
- The current exact branch and check results must be re-read from GitHub before any merge. Do not treat old PR #929 or #928 check results as validation of the rebased branch.

Execution constraints remain unchanged: no local repository, terminal, Work/Codex or TinyFish; do not modify branch protection or required checks; do not merge without all six required checks passing on the exact final head.
