# DKB Autonomous Engine — Phase 2: State-aware task planning

**Status:** implementation candidate; not yet merged or production-verified.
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

The AE workflow publishes this plan to the GitHub Actions run summary before its existing PR-validation dispatch logic. A manual run can therefore identify the current DKB task and its known blockers.

## What this phase does not claim

This increment is not an autonomous coding agent and does not replace TinyFish. It does not browse external sites, download source PDFs, interpret source evidence, write master data, create branches or PRs, repair failed CI, or merge changes. A successful planner result means only that the canonical task is sufficiently recorded and its referenced repository artifacts exist.

The planner is deliberately deterministic. It must not infer applicability, fill missing facts, re-run completed extraction, or change the canonical queue.

## Capability roadmap

| Capability | Required implementation | State |
|---|---|---|
| Read canonical project state and choose the declared task | State-aware planner | Implemented in this candidate |
| Check task prerequisites and detect missing artifacts | Read-only artifact preflight | Implemented in this candidate |
| Discover open PRs and dispatch missing validation | Existing GitHub Actions controller | Implemented; schedule still unverified |
| Run deterministic repository tools for a declared task | Explicit task-to-command registry with allowlisted arguments and artifact receipts | Not implemented |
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
- Planning is read-only and idempotent.
- Missing evidence or artifacts blocks the plan; it never triggers speculative extraction.
- No changes to branch protection or the six required checks.
- No automatic data import without source identity, exact configuration mapping and validated import specifications.
- No automatic merge except through the existing exact-head/current-main/six-check policy.
- The next implementation increment must add one allowlisted deterministic executor and prove it end-to-end on a non-destructive reporting task before source acquisition or master-data write-back is enabled.

## Candidate validation

The workflow contract includes in-memory smoke checks for a valid task, a missing artifact and a missing next package. These checks do not modify repository data or increase the canonical pytest baseline.
