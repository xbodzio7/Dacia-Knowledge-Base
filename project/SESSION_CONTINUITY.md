# Session continuity checkpoint — 2026-12-27

## Mandatory resume rule
There is exactly one active DKB task at a time. A new session must resume that task and work it to its explicit completion criteria before selecting, planning or starting another task/package. Do not treat a new conversation as permission to restart the roadmap or open a fresh workstream.

## Latest verified checkpoint
Compatibility anchor retained for established release-contract tests: historical workflow run `48153554705` and historical accelerated-policy baseline commit `c82ea20af6236c4fa34b5fd1ca2c07b3f6b6bb93`. These are historical references, not active task selectors.
The current task and source snapshot are the ones under **Current package and single active task**. `project/state.json` remains the canonical task selector.

## Read and verify
1. Read this checkpoint.
2. Read `project/state.json`; its `next_action` / `next_package.progress.next_action` is the single active task.
3. Refresh live GitHub `main`, open PRs and exact-head CI before repository changes.
4. Consult `project/SESSION_HISTORY.md` only for a specific historical fact; it is an archive, not a second task queue.
5. If checkpoint, state and live GitHub disagree, reconcile the discrepancy first. Do not silently choose a new task.

## Live repository snapshot
- Verified `main`: `ea9327e668ccb1dd2461e98060aa662b82de8a09` (PR #1299 merge; rechecked in the 2026-12-27 continuation).
- Open PR #1300: documentation/state continuity repair on branch `maintenance/continuity-and-prior-receipt-20261227`, based on `ea9327e668ccb1dd2461e98060aa662b82de8a09`. Refresh its live head SHA from GitHub before any check or merge.
- PR #1298 and #1299 are merged. Do not recreate their work.
- GitHub-first only. No local repo sync, terminal, Git Bash, Work, Codex or TinyFish.
- Preserve `main` protection and all six required checks. Auto-merge by squash only after all six pass on the exact current PR head.

## Current package and single active task
Package: `latest_official_cennik_current_state_reconciliation_20261215_001`.

**Active task — finish before anything else:** regenerate the six-family current-cennik residual/source-to-master reports through their canonical generators against one live `main` snapshot and current master fingerprints. Refresh only stale reports; do not manually edit generated outputs.

Completion criteria:
- reusable prior receipts are durably recorded and all source/master/evidence fingerprints are verified before reuse;
- no prior ledger or price comparison is rerun when its receipt fingerprints match;
- every relevant residual/source-to-master report is regenerated from its canonical generator;
- report input fingerprints match the same verified live `main` snapshot;
- report registry and generated documentation are consistent;
- residual facts have explicit dispositions (already present, missing/importable, duplicate, conflict, non-comparable or semantic deferral);
- page-inventory closure is not misrepresented as full printed-cell reconciliation;
- no completed analysis is repeated and no master row is changed without exact source/page/configuration proof and the existing protected approval path;
- `state.json` and this checkpoint are updated immediately after meaningful work and before selecting another task.

## Work already completed — do not repeat
- PR #1298 merged; merge commit `1bda3b9befd840137087f87e8ce085d57b48cd8b`. It added the read-only six-family master inventory generator and live-report refresh workflow.
- PR #1299 merged; merge commit / current main `ea9327e668ccb1dd2461e98060aa662b82de8a09`. It added the inventory JSON/Markdown report and registry entry.
- Main-push Repository Baselines and Quality runs for the current main were verified PASS.
- Read-only exact-fact ledger run `51999034361`: 2,278 retained import-spec facts classified `already_correct` (714 scalar values, 21 ranges, 297 commercial mappings, 1,246 availability observations); zero duplicate declarations and no master writes. This is not a full cell-by-cell reconciliation of all printed facts in six cenniks. Do not rebuild this ledger.
- Separate catalogue-price comparison: 75/75 matched. Do not repeat.
- All 51 current-cennik pages already have retained dispositions; do not extract/render PDFs again.
- Bigster follow-up: 18 selected Hybrid 155 dimension slots already exist in master.
- Striker follow-up: 121 page-7 dimension observations already exist in master.
- Completed Striker imports and the 130-candidate review remain complete; do not requeue the Striker task or repeat its candidate generation/triage.
- Run `51999034361` artifact was recovered and parsed: artifact ID `17931069920`, name `dkb-ae-execution-report`, SHA-256 `6d72a4efb497ba3de2b9d947ae7192f92ce78123c29cf07d23c9c564d96e346f`, original repository head `bd9dd4dc2e1e8658ffdabefd3a0851aea47e1d0c`. It contains 95 spec fingerprints, 4 master fingerprints, 9 current source/master input fingerprints, the full 2,278-fact ledger and the 75-fact price comparison. No analysis was rerun during recovery.
- The six-family live inventory report is `data/reporting/dacia_my26_current_cennik_live_master_inventory_20261226_001.json` and its Markdown counterpart. It explicitly retains residual dispositions and does not claim full printed-cell reconciliation.

## Current blockers / implementation findings
- The canonical reconciliation generator `tools/official_cennik_current_state_reconciliation.py` still calls `compare_retained_catalogue_prices(root)` and `build_exact_fact_ledger(root, manifest)` unconditionally from `run()`. It must be refactored to consume a fingerprint-verified prior receipt and fail closed on any mismatch; it must never silently recompute those completed analyses.
- `tests/test_official_cennik_current_state_reconciliation.py` currently exercises those analyses and must be adjusted to prove receipt reuse, mismatch blocking and no calls to the ledger/price functions.
- The existing workflow `current-cennik-live-report-refresh.yml` cannot create PRs with its current `GITHUB_TOKEN` permissions because repository Actions settings reject PR creation. Run `52021357860` generated report files on exact main snapshot `1bda3b9befd840137087f87e8ce085d57b48cd8b`; the generated files were subsequently published through PR #1299. Do not describe that automation as fully self-service until its token/permission blocker is actually resolved.
- PR #1300 CI first attempt: Repository Baselines, Residual Review Bundle, Reusable PDF source analysis and Windows package workflow passed; Quality failed because a legacy release-contract test requires historical workflow run `48153554705` to remain in this checkpoint. The historical anchor has been restored. Subsequent checkpoint/state notes advanced the branch head; the current branch head has no CI runs/statuses yet. Trigger the Quality workflow manually for this branch and verify every required check on the resulting exact SHA before merge. The previous failure was a documentation compatibility regression, not a product/data failure.

## Durable operating rules
- One writer at a time; no concurrent repository changes.
- One active task, one explicit completion definition, one next action. Do not start a second task while the first is active or blocked.
- A task is complete only when its output is durably saved, independently checked against live repository state, and recorded in `state.json` plus this checkpoint.
- At every meaningful checkpoint, record: task ID/scope, exact source and main SHA, work completed, artifacts/PR/run IDs, remaining blockers, and the one next action.
- When blocked, record the exact blocker and continue only safe work within the same task. Do not replace it with unrelated work.
- `state.json` is the canonical task selector; `SESSION_CONTINUITY.md` is the compact handoff; `SESSION_HISTORY.md` is historical evidence; `DECISIONS.md` stores durable policy.
- Keep product/data completion ahead of infrastructure and reporting work not required to close the active task.
- Update the canonical state and this checkpoint after each meaningful result, not at the end of a session.

## Safety and execution
- Current cenniks only; older editions are historical context.
- No PDF/OCR/rendering reruns where retained evidence exists.
- No inferred values; preserve semantic deferrals.
- No master-data writes outside the existing protected importer with exact package/manifest approval.
- Source-material rights review remains a final public-release gate, not a blocker to internal reconciliation.
