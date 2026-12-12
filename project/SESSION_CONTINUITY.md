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

**Snapshot date:** 2026-12-12  
**Repository:** `xbodzio7/Dacia-Knowledge-Base`  
**Last verified main SHA:** `475a826b4d4c64f9275ac88de323def25641673b` (PR #1044 squash-merged).

**Latest completed package:** `bigster_my26_20261102_hybrid155_voltage_import_20261212_001` — complete, PR #1044. Three 280 V Hybrid 155 observations and three exact source relationships were imported from the official 2026-11-02 Bigster cennik, printed page 6, for Expression, Extreme and Journey 4x2. Historical observations were preserved. All six required checks passed on exact PR head `d32c1810f09bac930b52431a1c03eda428a90ee3`; squash merge commit is `475a826b4d4c64f9275ac88de323def25641673b`.

**Canonical baseline after merge:** 2,080 tests; 48 master CSV files; 24,263 rows; 9,022 configuration values; 255 configuration import specs; 472 ranges; 28 range import specs; 11,098 availability records; 418 attributes; 30 categories.

**Next package:** `dacia_portfolio_missing_data_backlog_refresh_20261211_001` — planned. Regenerate the portfolio missing-data diagnostic from current main. Preserve 95 scoped configurations, four unscoped Sandero Hybrid155 configurations and six separately assessed Bigster automatic configurations. Do not repeat the eight exhausted source-candidate reviews or any completed PDF extraction.

**Current validation run:** Quality push run [#48962580857](https://github.com/xbodzio7/Dacia-Knowledge-Base/actions/runs/48962580857) is running on the merged main SHA. Its Python 3.14 job regenerates the missing-data analysis and uploads the source-gap diagnostic artifact. Inspect its final result and artifact before creating the durable backlog report. Repository Baselines run [#48962580839](https://github.com/xbodzio7/Dacia-Knowledge-Base/actions/runs/48962580839) passed on the same SHA.

**Next action:** retrieve the completed Quality run artifact, verify its generated report metadata/base SHA and scope counters, then create the canonical backlog refresh package and run the full package gates. If the diagnostic output is not available or does not correspond to current main, do not substitute the stale August report or invent counts.
