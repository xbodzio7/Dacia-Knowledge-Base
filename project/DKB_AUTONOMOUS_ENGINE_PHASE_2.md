# DKB Autonomous Engine — Phase 2: State-aware task planning

**Status:** planner and first allowlisted read-only executor merged to `main`; all six required PR checks passed; end-to-end AE workflow execution remains unverified.
**Purpose:** make every AE run useful before autonomous task execution is available.

## First capability increment

The engine has a deterministic, read-only planner that:

1. Reads only canonical project/state.json.
2. Selects the declared next_package; it does not invent a task or silently advance the queue.
3. Reads recorded outstanding steps and the next action.
4. Verifies that referenced local reports, ledgers, validators, tests and source artifacts exist.
5. Emits machine-readable JSON or a concise Markdown run summary.
6. Fails closed when the package is missing, inactive, lacks a recorded next action, or references missing artifacts.
7. Records its execution boundary: planning only, with no repository mutation or data import.

The AE workflow publishes this plan to the GitHub Actions run summary, then invokes one explicitly allowlisted executor for the current PDF evidence-ledger package. The executor validates the existing ledger against the source registry and referenced repository artifacts; it does not re-extract pages or alter data. The result is published to the run summary before PR-validation dispatch.

## What this phase does not claim

This increment is not an autonomous coding agent and does not replace TinyFish. Its first executor runs only the fixed PDF documentary-ledger validator for the one registered package. It does not browse external sites, download source PDFs, interpret new source evidence, write master data, create branches or PRs, repair failed CI, or merge changes. A successful executor result proves only that the existing ledger matches the registered source identity and referenced artifacts.

The planner is deliberately deterministic. It must not infer applicability, fill missing facts, re-run completed extraction, or change the canonical queue.

## Capability roadmap

| Capability | Required implementation | State |
|---|---|---|
| Read canonical project state and choose the declared task | State-aware planner | Implemented on `main` |
| Check task prerequisites and detect missing artifacts | Read-only artifact preflight | Implemented in this candidate |
| Discover open PRs and dispatch missing validation | Existing GitHub Actions controller | Implemented; schedule still unverified |
| Run deterministic repository tools for a declared task | Exact package-ID-to-command allowlist; no shell or PR-controlled arguments | Implemented on `main`; six required PR checks passed; planner and executor steps both exited successfully in manual run #49164798116; executor's detailed summary result still needs inspection |
| Recover failed validation safely | Failure classifier, retry policy and exact-head invalidation rules | Not implemented |
| Acquire public source documents | Source adapter with URL/provenance/hash/page identity checks | Not implemented |
| Browser interaction with dynamic/third-party sites | Authenticated browser adapter and bounded site workflows | Not implemented |
| Source interpretation and evidence decisions | Model-backed worker with source-first rules, candidate/page receipts and human escalation | Not implemented |
| Prepare and publish a package | Manifest-scoped writer, tests, PR lifecycle and exact-head merge gates | Partially available in existing repository workflows; not orchestrated by AE |
| End-to-end autonomous recovery | Durable task state, idempotency, retries, audit log and recovery tests | Not implemented |

## Architecture decision

AE should be the control plane, not a second copy of every DKB script:

- **Planner:** reads canonical state and selects one bounded task.
- **Executor registry:** maps approved task types to existing DKB CLI commands and GitHub workflows. No arbitrary shell commands or PR-supplied scripts.
- **Source adapters:** use deterministic HTTP/PDF capture for official public files first; use browser automation only where necessary.
- **Evidence worker:** interprets source material while preserving source identity, page boundaries, uncertainty and No-Repeat rules.
- **Publisher:** creates a manifest-scoped branch/PR and invokes existing quality gates.
- **Supervisor:** verifies exact SHAs, handles bounded retries, records receipts and stops at ACTION_REQUIRED boundaries.

Do not attempt to run a model agent inside GitHub Actions until a separately provisioned model endpoint and secret-management path are explicitly available. The ChatGPT session's reasoning and connected TinyFish tools are not automatically callable from a GitHub runner. The TinyFish connector is available to the assistant in this session, but that does not make it an authenticated service endpoint for repository workflows.

## Safety and acceptance

- Canonical state remains the single source of task selection.
- Planning and the first allowlisted validator executor are read-only and idempotent.
- Executor commands and arguments are fixed in trusted `main`; task state and PR content cannot provide executable text.
- Unknown package IDs do not trigger arbitrary commands; they are reported as not configured.
- Missing evidence or artifacts blocks the plan; it never triggers speculative extraction.
- No changes to branch protection or the six required checks.
- No automatic data import without source identity, exact configuration mapping and validated import specifications.
- No automatic merge except through the existing exact-head/current-main/six-check policy.
- The first allowlisted deterministic executor has passed all six required PR checks and is merged. Before source acquisition or master-data write-back is enabled, inspect the run summary from manual run #49164798116 to confirm the planner decision and executor's semantic result (the step exited 0, but its Markdown output was redirected to the Actions summary and is not present in the raw logs). The scheduled trigger is still unverified; manual workflow_dispatch is the available test path.

## Validation record — 2026-12-13

- PR #1061 (state-aware planner) was merged to `main` after the six required checks passed.
- PR #1062 (allowlisted read-only executor) was merged as `dc85d67175688ce07a461cc6dd13d0283527e906`; exact PR head `bbf1bc073eb8ffeb016533abb25f6a03bcdd1082`; all six required checks passed on that exact head.
- The executor is wired into `.github/workflows/dkb-autonomous-engine.yml` after the planner summary step. The implementation is merged, but no workflow run has yet verified the new executor's runtime output. Do not mark the end-to-end acceptance gate complete until a real AE run confirms it.

## Candidate validation

The workflow contract includes in-memory smoke checks for a valid task, a missing artifact, a missing next package, the exact allowlisted package binding and rejection of an unknown package. These checks do not modify repository data or increase the canonical pytest baseline.


## Runtime acceptance and Node.js 24 maintenance — 2026-12-13

- Manual run [#49164798116](https://github.com/xbodzio7/Dacia-Knowledge-Base/actions/runs/49164798116) completed with `success` on trusted `main` at `dc85d67175688ce07a461cc6dd13d0283527e906`. The safety contract passed; planner and allowlisted executor steps both ran and exited successfully. The raw job log does not contain their Markdown output because each step appends it to `$GITHUB_STEP_SUMMARY`; do not infer the executor's semantic `success` outcome solely from exit code 0 (unknown package IDs are intentionally skipped with exit 0).
- The schedule remains unverified: the workflow is active, but the repository-wide `event=schedule` run query still returned zero records on 2026-12-13. Manual dispatch success does not prove scheduler delivery.
- The manual run exposed a Node.js 20 deprecation annotation for the pinned `actions/github-script` v7 SHA. Upstream v8 is the first major using Node 24; v9 is current and also uses Node 24. A dedicated maintenance PR updates the action to the verified v9 commit SHA `3a2844b7e9c422d3c10d287c895573f7108da1b3`. The script uses the injected `github` client and does not import `@actions/github`, so the v9 `require()` breaking change does not affect this script. The update must pass all six required repository checks and a real AE run before being accepted.
