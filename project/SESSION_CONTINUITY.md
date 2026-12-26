# Session continuity checkpoint — 2026-12-26

## Mandatory resume rule
There is exactly one active DKB task at a time. A new session must resume that task and work it to its explicit completion criteria before selecting, planning or starting another task/package. Do not treat a new conversation as permission to restart the roadmap or open a fresh workstream.

## Latest verified checkpoint
Compatibility anchor retained for established release-contract tests. Historical workflow run `48153554705` is part of the verified checkpoint history; Historical commit `c82ea20af6236c4fa34b5fd1ca2c07b3f6b6bb93` is retained as the accelerated-policy baseline; current live checkpoint details are recorded below. This heading is not a separate task queue. The current task and source snapshot are the ones under **Current package and single active task**.

## Read and verify
1. Read this checkpoint.
2. Read `project/state.json`; it is the canonical selector and its `next_action` / `next_package.progress.next_action` are the single active task.
3. Refresh live GitHub `main`, open PRs, branches and relevant exact-head CI before repository changes.
4. Consult `project/SESSION_HISTORY.md` only for a specific historical fact; it is an archive, not a second task queue.
5. If the checkpoint, state and live GitHub disagree, reconcile the discrepancy first. Do not silently choose a new task.

## Live repository snapshot
- `main`: `4bc4434dd3accd72553cfb1393652d0d79b18989` (observed 2026-12-26).
- Open PRs: 0 at the time of this checkpoint.
- PR #1296 and #1295 are merged. Do not reopen completed work.
- GitHub-first only. No local repo sync, terminal, Git Bash, Work, Codex or TinyFish.
- Preserve `main` protection and all six required checks. Auto-merge by squash only after all six pass on the exact current PR head.

## Current package and single active task
Package: `latest_official_cennik_current_state_reconciliation_20261215_001`.

**Active task — finish before anything else:** regenerate the six-family current-cennik residual/source-to-master reports through their canonical generators against one live `main` snapshot and current master fingerprints. The older 2026-12-10 residual report and 2026-12-15 delta report are stale after subsequent Striker/Jogger/Bigster changes. Do not manually edit generated outputs.

Completion criteria:
- every relevant residual/source-to-master report regenerated from its canonical generator;
- report input fingerprints match the same verified live `main` snapshot;
- report registry and generated documentation are consistent;
- residual facts have explicit dispositions (already present, missing/importable, duplicate, conflict, non-comparable or semantic deferral);
- page-inventory closure is not misrepresented as full printed-cell reconciliation;
- no completed analysis is repeated and no master row is changed without exact source/page/configuration proof and the existing protected approval path;
- `state.json` and this checkpoint are updated with the completed result before selecting another task.

## Work already completed — do not repeat
- PR #1293/#1296 continuity and evidence work is merged; no open PRs at checkpoint.
- Read-only exact-fact ledger run `51999034361`: 2,278 retained import-spec facts classified `already_correct` (714 scalar values, 21 ranges, 297 commercial mappings, 1,246 availability observations); zero duplicate declarations and no master writes. This is not a full cell-by-cell reconciliation of all printed facts in six cenniks. Do not rebuild this ledger.
- Separate catalogue-price comparison: 75/75 matched. Do not repeat.
- All 51 current-cennik pages already have retained dispositions; do not extract/render PDFs again.
- Bigster follow-up: 18 selected Hybrid 155 dimension slots already exist in master.
- Striker follow-up: 121 page-7 dimension observations already exist in master.
- Completed Striker imports and the 130-candidate review remain complete; do not requeue the Striker Ollama task or repeat its candidate generation/triage.

## Durable operating rules
- One writer at a time; no concurrent repository changes.
- One active task, one explicit completion definition, one next action. Do not start a second task while the first is active or blocked.
- A task is complete only when its output is durably saved, independently checked against live repository state, and recorded in `state.json` plus this checkpoint.
- At every meaningful checkpoint, record: task ID/scope, exact source and main SHA, work completed, artifacts/PR/run IDs, remaining blockers, and the one next action.
- When blocked, record the exact blocker and continue only safe work within the same task. Do not replace it with unrelated work.
- Do not create parallel task lists or duplicate reports. `state.json` is the canonical task selector; `SESSION_CONTINUITY.md` is the compact handoff; `SESSION_HISTORY.md` is historical evidence; `DECISIONS.md` stores durable policy.
- Keep product/data completion ahead of infrastructure and reporting work not required to close the active task.

## Safety and execution
- Current cenniks only; older editions are historical context.
- No PDF/OCR/rendering reruns where retained evidence exists.
- No inferred values; preserve semantic deferrals.
- No master-data writes outside the existing protected importer with exact package/manifest approval.
- Source-material rights review remains a final public-release gate, not a blocker to internal reconciliation.

## Continuity repair PR status
- PR #1297: https://github.com/xbodzio7/Dacia-Knowledge-Base/pull/1297
- The continuity/state/decision changes are under exact-head CI validation; squash auto-merge is enabled and will merge only when all six required checks pass on the latest PR head.
- The current active task remains the six-family canonical residual-report refresh. Do not start it on a parallel branch while this continuity PR is open; wait for its merge and then resume the same active task.
