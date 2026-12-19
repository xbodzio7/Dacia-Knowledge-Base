# DKB Autonomous Engine — Phase 2: State-aware task planning

**Status:** planner and first allowlisted read-only executor merged to `main`; this increment improves runtime observability; schedule delivery and full autonomous authoring remain unverified.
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

The AE workflow publishes this plan to the GitHub Actions run summary, then invokes one explicitly allowlisted executor for the current PDF evidence-ledger package. The executor validates the existing ledger against the source registry and referenced repository artifacts; it does not re-extract pages or alter data. Both planner and executor output are now streamed to the job log and appended to the run summary, with pipeline failure propagation enabled.

## What this phase does not claim

This increment is not an autonomous coding agent and does not replace TinyFish. Its first executor runs only the fixed PDF documentary-ledger validator for the one registered package. It does not browse external sites, download source PDFs, interpret new source evidence, write master data, create branches or PRs, repair failed CI, or merge changes. A successful executor result proves only that the existing ledger matches the registered source identity and referenced artifacts.

The planner is deliberately deterministic. It must not infer applicability, fill missing facts, re-run completed extraction, or change the canonical queue.

## Capability roadmap

| Capability | Required implementation | State |
|---|---|---|
| Read canonical project state and choose the declared task | State-aware planner | Implemented on `main` |
| Check task prerequisites and detect missing artifacts | Read-only artifact preflight | Implemented on `main` |
| Discover open PRs and dispatch missing validation | Existing GitHub Actions controller | Implemented; schedule still unverified |
| Run deterministic repository tools for a declared task | Exact package-ID-to-command allowlist; no shell or PR-controlled arguments | Implemented on `main`; runtime step execution observed in manual run #49164798116 |
| Make planner/executor outcomes observable in both job logs and run summary | `tee` output with `pipefail`; contract assertions | Implemented in this increment; runtime acceptance pending |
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

Do not attempt to run a model agent inside GitHub Actions until a separately provisioned model endpoint and secret-management path are explicitly available. The ChatGPT session's reasoning and connected browser tools are not automatically callable from a GitHub runner. A browser connector available in an assistant session is not an authenticated service endpoint for repository workflows.

## Safety and acceptance

- Canonical state remains the single source of task selection.
- Planning and the first allowlisted validator executor are read-only and idempotent.
- Executor commands and arguments are fixed in trusted `main`; task state and PR content cannot provide executable text.
- Unknown package IDs do not trigger arbitrary commands; they are reported as not configured.
- Missing evidence or artifacts blocks the plan; it never triggers speculative extraction.
- No changes to branch protection or the six required checks.
- No automatic data import without source identity, exact configuration mapping and validated import specifications.
- No automatic merge by AE in this phase. PR merges remain a separately controlled maintainer action under the exact-head/current-main/six-check policy.
- The first allowlisted deterministic executor has passed all six required PR checks and was observed executing in manual run #49164798116. That run's Markdown output was only in the Actions summary, so the exact semantic result was not independently inspected from the raw job log.
- The schedule remains unverified; manual workflow_dispatch success does not prove scheduler delivery.

## Validation record — 2026-12-13

- PR #1061 (state-aware planner) was merged to `main` after the six required checks passed.
- PR #1062 (allowlisted read-only executor) was merged as `dc85d67175688ce07a461cc6dd13d0283527e906`; exact PR head `bbf1bc073eb8ffeb016533abb25f6a03bcdd1082`; all six required checks passed on that exact head.
- PR #1065 upgraded `actions/github-script` to the pinned v9 / Node 24 release; merged to main after all six required checks passed. A post-merge AE run is still needed to verify runtime compatibility.
- Manual run #49164798116 executed the planner and executor steps successfully, but their output was not mirrored into raw job logs.

## Runtime observability increment — 2026-12-13

- Candidate branch: `ae/phase-2-executor-observability-20261213`.
- Workflow steps now run the planner and executor through `tee -a "$GITHUB_STEP_SUMMARY"`, so their complete Markdown result is visible in both the raw step log and the Actions run summary.
- Both steps explicitly use Bash and `set -o pipefail`; a failing Python process can no longer be hidden by a successful `tee` process.
- The safety contract requires the dual-output pattern and rejects the previous summary-only redirection.
- No executor permissions, package allowlist, workflow triggers, concurrency, PR-dispatch policy, branch protection, required checks, master data or canonical state were changed.
- Runtime acceptance is pending the six required checks, merge and a real post-merge AE run. That run must show the planner's selected package and the executor's explicit semantic status (for example `success` or `skipped_no_allowlisted_executor`), not merely a zero exit code.


## Reactive main-push trigger — 2026-12-14

- Added a narrowly filtered `push` trigger for trusted `main` changes to the AE workflow itself, canonical `project/state.json`, or `tools/dkb_autonomous_engine_*.py`.
- This provides a reactive fallback when the GitHub scheduled event is delayed or not delivered. The existing periodic schedule and manual dispatch remain unchanged; this does not prove or repair scheduler delivery.
- The existing job-level `refs/heads/main` guard remains mandatory. The workflow continues to check out trusted `main`; it does not execute code from PR branches.
- No loop is expected: the workflow's planner and executor are read-only, and dispatching PR validation runs does not push to `main`.
- The safety contract now checks the exact branch/path allowlist. Permissions, concurrency, executor allowlist, PR dispatch policy, six required checks and branch protection are unchanged.
- Acceptance criterion: merging this trigger change should produce an AE run with event `push`; inspect its raw logs for the planner's selected package and the executor's explicit semantic status. This is separate from verifying a real `schedule` event.


## Runtime acceptance and scope correction — 2026-12-14

- Post-PR #1080 main-push AE run [#49254378446](https://github.com/xbodzio7/Dacia-Knowledge-Base/actions/runs/49254378446) completed successfully on main SHA `2ed74f60ba6f9a5032b72b99f0c0776222f0f81e`. Raw logs confirm the safety contract PASS, canonical planner `ready_for_maintainer`, allowlisted executor `success`, and PDF documentary-ledger validator PASS. The PR-dispatch step also completed successfully. This validates the current controller/planner/first-executor runtime path, not autonomous source interpretation or data authoring.
- Scheduled delivery has been observed at least once in run #49232656955. This is not a guarantee of every scheduled interval; the filtered main-push trigger is also verified.
- Current AE boundary remains: one fixed read-only ledger validator is executable. Source acquisition, browser interaction, evidence interpretation, master-data writing, branch/PR authoring, safe retry/recovery and AE-managed merge are not implemented. The engine is not yet at target functionality.
- Do not use the stale Spring MY26 dimension/DC40 package as the next task: it was already completed in PR #870. The current canonical task after closing the PDF evidence reliability guard is the Sandero Stepway full 21-page brochure inventory and source-to-master reconciliation. Existing pages 17–19 must be reused, not repeated.
- TinyFish is not a required component or default execution path. AE remains the intended control plane; any future model-backed worker requires an explicitly provisioned and secured model endpoint rather than assuming a ChatGPT session is callable from GitHub Actions.


## Next-package correction — 2026-12-14

The 2026-11-26 brochure readiness report's Stepway recommendation is stale. The Stepway 21-page inventory and the December 8 visual/source-to-master reconciliation are both complete, and the Sandero hatchback residual gap closure is complete in PR #1049/#1052. Do not select or repeat those packages. The canonical next task is `official_dacia_brochure_portfolio_readiness_refresh_20261214_001`, which must reconcile all six brochure sources against current-main reports/master data and select one genuinely incomplete source scope. The historical readiness report is not a live queue.


## Queued-package orchestration guard — 2026-12-14

- Post-PR #1082 AE push run #49333863740 exposed a control-flow defect: the canonical next package was correctly `planned`, but the planner returned exit code 2 for `blocked_package_not_active`. Because the workflow uses `pipefail`, the job stopped before the independent open-PR validation dispatcher ran.
- The planner now reports a fully referenced package with status `planned` as `queued_for_activation`. This is a successful orchestration/queue result, not a claim that the package is active or executed.
- The executor remains fail-closed: `queued_for_activation` is not eligible for any executor and must produce `skipped_no_allowlisted_executor`. Missing artifacts, missing next action, inactive/complete packages and malformed state remain blocking errors.
- Regression contract covers queued, active, missing-artifact, empty-queue and completed-package cases, including exit-code semantics.
- This repair prevents a valid queued package from suppressing independent PR-gate dispatch. It does not activate the package, perform Sandero PDF review, create data imports or provide a general-purpose autonomous agent. Those remain separate capability increments.
- PR #1082 merged as `fbbd970690b4fffc7458c2d9c8db3e19466aa309`; the canonical next package is `sandero_brochure_visual_inventory_and_source_to_master_reconciliation_20261214_001`, still `planned` pending a dedicated execution package/adapter.
- Schedule delivery has been observed in run #49232656955; the current post-merge push run #49333863740 is a counterexample to workflow success before this guard, not evidence that scheduling is broken.


## Queue guard merged and selective CI dispatch cost — 2026-12-14

- PR #1083 merged as `68c13a2fd0f7cc1b2ac2f40a8d9690f30962d6b1`. Its six required checks passed on exact head `3650520e4fab85bdfe1540e2f4ae568748f6854e`.
- A canonical package in `planned` state is now reported as `queued_for_activation` and returns a successful planner exit code. This allows independent PR-validation dispatch to proceed. It is not executable: the allowlisted executor still returns no execution spec for queued packages.
- CI audit found 14 non-required reporting/export/release workflows whose broad `tools/**` pull-request path filter caused them to run for AE-only Python changes. PR #1084 excludes only `tools/dkb_autonomous_engine_*.py` from those 14 filters. Existing positive paths for data, source, tests, other tools and workflow changes remain intact. Required checks, permissions and branch protection are unchanged.
- The PR that introduces the filter changes those workflow files, so the 14 affected workflows still run for that PR itself. The savings apply to later PRs limited to AE implementation files.
- Remaining capability boundary: AE still does not author source analyses/import packages. The next capability increment should be a narrowly allowlisted, provenance-checked PDF page-render adapter that reuses existing text/candidate evidence and emits retained page-operation receipts; do not broaden to arbitrary paths, shell commands or unrestricted browser automation.

- The same PR also narrows each affected workflow's `.github/workflows/**` positive filter to its own workflow file. Shared `.github/actions/**` remains watched. This avoids cross-trigger fan-out when a single unrelated workflow is edited.

- The AE safety-contract checker now verifies all 14 path-filter contracts: each workflow watches its own workflow file, retains shared-action/data/test/source/tool triggers, excludes AE-only scripts from the broad tool glob, and preserves manual dispatch. This prevents accidental removal or misordering of the negative path guard.


## Runtime acceptance and CI dispatch efficiency — 2026-12-14

- PR #1083's planned-package queue handling was runtime-verified after #1084 merged. AE run #49347765759 on main `fc41af1822bb2ccbeb4c3a97fea7b885c29707a9` passed the safety contract, selected the canonical Sandero package as `queued_for_activation`, returned `skipped_no_allowlisted_executor` without error, and completed independent PR-validation dispatch.
- PR #1084 merged as `fc41af1822bb2ccbeb4c3a97fea7b885c29707a9` after all six required checks passed on exact head `b845344b0573419fa92e546bf43adf6a9bdc6819`. Fourteen non-required reporting/export/release workflows still ran for this PR because the PR itself changes their workflow files; expected savings apply to future AE-only changes and remain unmeasured until such a PR.
- Two optional release-download workspace-index subjobs failed their own 14 assertions on Linux and Windows; this did not affect the six required checks or the merge. Track as a separate existing workflow issue rather than attributing it to the AE change.
- AE remains a state-aware planner/controller with a single read-only ledger validator. The Sandero brochure package is queued but not executable yet; no page rendering, source interpretation or master-data authoring was performed.


## Sandero brochure render-only capability — 2026-12-14

- Historical PR #752 audit identifies p.16 (engine table), p.17-18 (equipment matrices) and p.19 (dimension drawing) as previously visually inspected. Multimedia/safety visual review is not page-disambiguated; p.8-10 are conservatively excluded from new operations.
- A dedicated fixed-source render-only workflow and tested helper are under development. The allowlist is one Sandero brochure package and exact archived PDF SHA/page count; fixed page scope is 1-7, 11-15, 20-21 (14 pages). It records per-page image SHA-256 and renderer/runtime provenance; it performs no text extraction or OCR.
- The workflow is not yet merged or dispatched. AE still has no executor/dispatcher for this brochure package. Do not describe the package as executed until the workflow artifact has been retained and reviewed.

## Sandero render-only workflow merged; AE execution boundary — 2026-12-14

- PR #1086 merged as `8e0c6b5610c4df6e150b1072612a16758cea235c` after all six required checks passed on exact head `03f57067844bd588063adf69662be97ffdeceeb2`; base `main` was current and protected.
- The fixed render-only workflow is now present on `main`. It targets the registered Sandero hatchback PDF SHA `adee5017a405a22dffaca0555b47b84b718f2166534652c9863ba2f97f325f97`, expects 21 pages and renders exactly 14 pages: 1–7, 11–15, 20–21. It does not run text extraction or OCR.
- Post-merge AE run #49353597362 succeeded: safety contract PASS; planner selected the Sandero package as `queued_for_activation`; executor returned `skipped_no_allowlisted_executor`; independent PR validation dispatch completed. This proves orchestration continuity, not execution of the brochure task.
- The workflow has only `workflow_dispatch` for execution. Current GitHub connector exposes read operations and PR/file operations but no workflow-dispatch action; no dispatch or render artifact is claimed. AE also lacks the narrow allowlisted dispatcher for this package.
- Correction: earlier state text said 15 pages; the fixed page allowlist contains 14. Canonical state and generated summary are corrected in the follow-up checkpoint PR.

## Operating-method assessment — 2026-12-14

The GitHub-first, small-package, exact-head-validated workflow remains the safest operating model, but it is not yet optimal for throughput. The main inefficiencies are (1) AE can plan but not execute this package, (2) task-specific workflows still require manual dispatch, (3) many independent PRs repeat the same six-check validation, and (4) historical status documents can drift unless every run writes one canonical receipt. Improvements should be incremental: a package-specific, fixed-input dispatch adapter; reusable source-operation receipts; event-driven execution after merge; selective non-required CI; and a single end-of-run state update. Preserve all six required checks and main protection. Do not introduce arbitrary shell/path execution, a generic browser agent, or a TinyFish dependency.

## Sandero allowlisted dispatch adapter — implementation candidate, 2026-12-14

- The AE workflow now has a narrowly scoped dispatch step for exactly one package ID, one archived Sandero PDF path and one expected SHA-256. It dispatches only the fixed `sandero-brochure-render-only.yml` workflow on `main`, passing the package ID choice input.
- Before dispatch it checks the canonical `project/state.json` package identity/status/source metadata and verifies the source file exists in the checked-out trusted main tree.
- An idempotency guard searches prior `workflow_dispatch` runs for the same workflow, `main` branch and exact AE commit SHA. Any existing run, regardless of success/failure/pending, suppresses duplicate dispatch; failed runs are not blindly retried.
- The workflow-contract checker now requires the package ID, exact source SHA/path, workflow filename, event, input, idempotency lookup and local source existence guard. This remains one explicit allowlist entry, not arbitrary workflow dispatch.
- This is a candidate implementation on an unmerged branch. Runtime acceptance is pending the six required checks, merge and a post-merge AE run. No Sandero render has yet been performed.


## First autonomous task dispatch and Sandero render acceptance — 2026-12-14

- PR #1088 added a fixed, package-specific dispatch adapter: trusted `main` only; exact Sandero package ID, source path and SHA; fixed workflow filename/ref/input; idempotency lookup; no arbitrary path, workflow, ref or shell input. PR #1088 merged as `7b849de5eb5f7509f6eafab83ff1a923125013b0` after all six required checks passed on exact head `4c24cfc45e50b123f7a79e76582f08449d41482e`.
- Post-merge AE run [#49357557532](https://github.com/xbodzio7/Dacia-Knowledge-Base/actions/runs/49357557532) executed the dispatcher step successfully. It automatically dispatched [Sandero render run #49357596162](https://github.com/xbodzio7/Dacia-Knowledge-Base/actions/runs/49357596162) on trusted main. This is the first runtime-confirmed package-specific task dispatch by AE; no TinyFish or user action was required.
- The render job completed successfully and uploaded artifact ID `16794175734`; ZIP SHA-256 `a6edb94a045de5491ffb6effb1231ce9021cf0671d143c5790b9ed9a4b053b52`. The exact manifest and page-level visual classifications are recorded in `data/reporting/sandero_brochure_render_only_receipt_20261214_001.md`.
- The result proves AE can dispatch one fixed task workflow; it does not yet prove autonomous artifact ingestion, semantic validation, report generation, state transition, general task execution, retry/recovery, PR authoring or AE-managed merge. Artifact ingestion and receipt publication still require the assistant/maintainer workflow.
- Capability roadmap update: fixed allowlisted task dispatch = implemented and runtime-accepted for one package; artifact/result ingestion = not implemented; generalized source interpretation/data authoring = not implemented.


## Sandero artifact integrity verification — 2026-12-14

- Downloaded the original GitHub Actions artifact for render run #49357596162 (artifact ID `16794175734`) through the GitHub artifact API; the downloaded ZIP SHA-256 independently matched the recorded digest `a6edb94a045de5491ffb6effb1231ce9021cf0671d143c5790b9ed9a4b053b52`.
- Independently checked the ZIP entry inventory (one manifest plus exactly 14 allowlisted PNGs), manifest SHA-256 `50e736c2e8fac966ab2638d4db9532287e4413fe1857cb442ac4d4fc2252e5ef`, source PDF identity, 21-page count, render-only/no-OCR flags, page sequence, PNG signatures, each image byte size and each per-page SHA-256. All checks passed.
- Durable page-level verification receipt: `data/reporting/sandero_render_artifact_verification_receipt_20261214_001.json`. This preserves all 14 image hashes and sizes even after the 30-day GitHub artifact expires; image bytes themselves remain in the GitHub Actions artifact, not committed to the repository.
- Added a fixed-identity verifier and regression tests: `tools/dkb_sandero_render_artifact_verify.py` and `tools/test_dkb_sandero_render_artifact_verify.py`. The verifier rejects a different archive digest, manifest, source identity, page set, unsafe/extra ZIP entry, non-PNG bytes or per-page hash/size mismatch. It is intentionally bound to this one artifact; it is not a generic arbitrary artifact ingestion interface.
- This is an independently verified result receipt, not yet an autonomous GitHub workflow_run ingestion or automatic repository publication capability. Next increment: a least-privilege, fixed-workflow result adapter that obtains run/artifact metadata itself, invokes this verifier, and opens a narrowly scoped PR for the receipt without accepting arbitrary run IDs, artifact IDs, paths or executable input.


## Fixed residual Sandero page dispatch — 2026-12-14

- Added a second exact package/workflow binding for Sandero physical pages 8–10, separate from the completed 14-page render. The dispatcher is gated by trusted `main`, the canonical Sandero package identity/source SHA, existence of the initial verified artifact receipt, and absence of a residual verification receipt.
- It queries prior workflow-dispatch runs for the same main SHA before dispatching; it does not blindly retry a failed, pending or completed run. The task workflow is fixed to `.github/workflows/sandero-residual-pages-render-only.yml` and the renderer is fixed to pages `(8, 9, 10)`.
- Renderer checks the immutable registered PDF SHA-256 and exact 21-page count, uses Poppler 24.02.0 at 120 DPI, records page-level hashes/runtime provenance, and performs neither text extraction nor OCR.
- This is still deterministic rendering only. Visual interpretation, artifact ingestion, durable residual receipt publication and canonical completion remain separate capabilities; no claim of full autonomous source assimilation is made.


## Sandero residual page render completion — 2026-12-14

- The renderer-only dispatch path was corrected by PR #1093 and executed automatically from trusted `main`. AE run #49400159481 dispatched residual workflow #49400200028; no TinyFish or user action was involved.
- Workflow #49400200028 rendered exactly physical pages 8, 9 and 10 of the fixed-source Sandero brochure. It used Poppler 24.02.0 at 120 DPI and performed neither text extraction nor OCR.
- Artifact #16812639315 was independently downloaded and verified against ZIP digest `d343c521f836ed38fe2c005eb55460cc242e916d2d50e654f8c42667cd91e4f6`, manifest digest `a1b4914e003d9473760fd31b15bc7dac18ee9aa8bab92db44662ccc9f7951cb9`, exact archive-entry allowlist, PNG signatures and all per-page hashes/sizes. Durable receipt: `data/reporting/sandero_residual_pages_8_10_verification_receipt_20261214_001.json`.
- Visual scope: p.8 YouClip/cabin visuals; p.9 multimedia systems; p.10 driver-assistance/safety marketing illustrations. These pages do not establish trim-level availability or surcharges. No master-data changes were made.
- A fixed-identity verifier and PNG-signature regression tests are now included. This still does not constitute a generic workflow-run ingestion service; the verifier is deliberately bound to this one artifact.
- Remaining task is a bounded source-to-master reconciliation, then close the Sandero brochure source review only if every material fact and existing deferral is accounted for. Do not re-render pages or reopen accepted observations 9054–9065.

## Sandero page 8–10 reconciliation — 2026-12-14

- PR #1094 merged as `3112c16d5ae912f999977d8638875c22a8574f76`; all six required checks passed on exact head `826abe914467c65fa2348658cda7aa756a131481`.
- Bounded reconciliation report: `data/reporting/sandero_brochure_pages_8_10_source_to_master_reconciliation_20261214_001.json`.
- Physical page 8 (printed 7): YouClip three-point standard count already represented by observations 9054–9057; two extra headrest mounts are accessory-only.
- Physical page 9 (printed 8): Media Display four-speaker/three-front-USB-C base state already represented by observations 9058–9065; optional Media Nav Live six-speaker package is not promoted to standard equipment.
- Physical page 10 (printed 9): ADAS claims are already covered by dated official MY26 equipment-matrix records for the exact four linked Sandero Eco-G 120 Expression/Journey configurations. Marketing illustrations do not expand trim applicability.
- No master data changed; no new observation, availability row, source link, attribute or import spec. The reconciliation is complete, but the canonical source-audit coverage label remains unchanged until its document and generated dependencies are refreshed and validated.
- This confirms a safe evidence-classification step, not autonomous semantic interpretation by AE: assistant/maintainer still performed the semantic comparison and published the durable report. AE dispatch remains package-specific and does not ingest artifacts or author master data.


## Queued current-cennik prerequisite preflight — 2026-12-15

The canonical queue now selects `latest_official_cennik_current_state_reconciliation_20261215_001`. AE has an exact package-ID allowlist entry for one **preflight-only** command while that package remains `planned` / `queued_for_activation`.

- `tools/official_cennik_current_source_preflight.py` compares the six current source entries with `data/master/sources.csv`, hashes the actual archived PDF bytes, verifies source-to-configuration links against the configuration registry, and checks current/historical role separation.
- `PREFLIGHT_REGISTRY` maps only the exact current-cennik package ID to that fixed script. It accepts only the expected `source_cennik_reconciliation` kind while the planner reports `queued_for_activation`; it stops running once the package leaves the planned queue state.
- The result is explicitly `preflight_success` or `preflight_failed`, not package execution success. Unknown package IDs and other queued packages remain skipped.
- The check is read-only and uses only standard-library Python. It does not count PDF pages, interpret price/equipment/technical cells, reconcile master data, activate the package, extract PDFs, import data, create branches/PRs or merge changes.
- This allows the periodic/push AE controller to verify prerequisites for the selected cennik task without weakening the planned-package activation guard or pretending the six-family reconciliation has been performed.

Runtime acceptance is pending the merge and a post-merge AE run. That run must show `preflight_success`, six actual archived-byte hashes verified, all six current source identities and source/configuration links, and the explicit read-only scope boundary. The separate current-cennik reconciliation package remains planned until its governed activation/implementation path is completed.


## Active-package dispatch defect and correction — 2026-12-19

The post-PR #1150 production run #50500808040 exposed a concrete executor-routing defect. The canonical package was `latest_official_cennik_current_state_reconciliation_20261215_001`, with kind `current_cennik_reconciliation` and status `active`. The planner correctly returned `ready_for_maintainer`, but the executor preflight accepted only `queued_for_activation` and required the obsolete kind `source_cennik_reconciliation`. The executor therefore reported `skipped_no_allowlisted_executor` while the workflow itself remained green.

The Phase 3 correction changes the exact package-kind binding to `current_cennik_reconciliation` and permits the registered read-only cennik reconciliation for both queued and active plans. It does not broaden the command allowlist, accept paths or shell text from project state, or grant write permissions. Contract tests now cover the actual active state and reject unknown package IDs, wrong kinds and blocked plans.

**Important boundary:** this correction makes the canonical cennik audit execute; it is not yet a data importer or autonomous publisher. The cennik runner is intentionally read-only. Source interpretation, import authoring, manifest-scoped staging, artifact write-back, PR creation and bounded recovery remain separate Phase 3/4 capabilities. See `project/DKB_AUTONOMOUS_ENGINE_PHASE_3.md`.
