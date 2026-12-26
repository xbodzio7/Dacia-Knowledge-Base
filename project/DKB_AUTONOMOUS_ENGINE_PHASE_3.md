# DKB Autonomous Engine — Phase 3: Controlled package execution

**Status:** in progress — active-package routing and production preflight verified; controlled import/publish still outstanding  
**Owner objective:** make AE perform bounded DKB work end-to-end where deterministic repository automation is sufficient, while retaining source/evidence safeguards and the existing six-check merge policy.

## Production defect found — 2026-12-19

After PR #1150 merged as `e1bfbbe20db7eb680e5ea23bd894aa23a97fecfc`, post-merge AE run #50500808040 selected the correct canonical package:

- ID: `latest_official_cennik_current_state_reconciliation_20261215_001`
- kind: `current_cennik_reconciliation`
- status: `active`
- planner result: `ready_for_maintainer`

The executor still returned `skipped_no_allowlisted_executor`. The registry gate was stale in two ways: it accepted only the obsolete package kind `source_cennik_reconciliation`, and the preflight function accepted only `queued_for_activation`, not the active plan status. The job was green despite doing no package work.

PR #1151 merged to main as `9b6cc370959b767a15c5d1780e73d3e681fe79f7`. Post-merge run #50517006829 completed successfully. Its logs confirm `ready_for_maintainer`, the exact canonical package ID, executor `official-cennik-current-state-reconciliation`, result `preflight_success`, exit code 0, and a real invocation of `official_cennik_current_state_reconciliation.py --json`. The report verified six current source identities, all retained physical-page evidence, current master fingerprints and six importer contracts with no errors. It explicitly states that this is a partial price-only comparison and does not resolve semantic deferrals. No PDF pages were re-extracted or rendered, and no master data was imported.

## Implemented in this increment

1. Bind the fixed cennik reconciliation command to the canonical package ID and current kind `current_cennik_reconciliation`.
2. Permit this read-only preflight for `queued_for_activation` and `ready_for_maintainer` plans.
3. Keep the command and arguments fixed in trusted code. No shell text, script path or CLI arguments are accepted from state/PR data.
4. Keep the workflow's `contents: read` and `pull-requests: read` permissions unchanged.
5. Keep the cennik runner read-only: it verifies archived source identities, retained physical-page dispositions, master fingerprints and six model importer contracts. It does not import data or resolve semantic deferrals.

## Follow-up verification — 2026-12-19

PR #1153 merged as d1689fde67e78a4ef19421ff204dab439a377dae after all six required checks passed on exact head 385053055922adad56c262eb6c112e8a291417ba. The AE workflow now writes the executor's single Markdown output to a runner-local file while preserving the job summary, then uploads that exact report as a 90-day Actions artifact. This gives durable retrieval for the retention window without rerunning the audit; it is not yet a permanent repository receipt.

The detailed code review found two existing mechanisms that should be composed, not duplicated:

- tools/package_workflow.py validates version-1 package manifests (branch, exact base SHA, one commit, commit subject and exact changed paths), and tools/package_publish.py validates a quality receipt, stages exactly the manifest paths, commits once and can push only when explicitly requested. These are useful package-publication primitives, but they operate on an already-prepared Git worktree; they do not themselves create an isolated importer staging checkout or verify a source-evidence receipt.
- The Stepway read-only runner and privileged write-back demonstrate the isolated staging + tar SHA-256 manifest + separate privilege boundary. However, the write-back is not generic: it hard-codes the Stepway artifact name, exact ten-file allowlist, importer commands, PR/run/artifact inputs and post-write checks.

Therefore the next implementation slice must define a package-scoped declarative manifest and a trusted importer registry, then generalize the Stepway staging/receipt/write-back pattern while reusing package_publish.py where its contract fits. Do not execute arbitrary command strings from package JSON, and do not activate any cennik importer with --apply without a new, explicit source-backed import manifest.

## Target architecture

AE is the control plane and execution supervisor; it should reuse existing DKB importers, validators, report generators and package workflows rather than duplicate them.

| Capability | Required behavior | State |
|---|---|---|
| Canonical task selection | Read `project/state.json`, validate referenced artifacts and select one declared package | Implemented |
| Exact package dispatch | Match package ID + kind + lifecycle status to a trusted executor | Implemented for the canonical active cennik read-only task; production verified in run #50517006829 |
| Deterministic read-only audits | Execute fixed source/master/report validators and publish semantic result | Production verified for current-cennik preflight; 90-day workflow-artifact retention implemented; permanent repository receipt still needed |
| Declarative import execution | Read a versioned package manifest; validate source SHA, source/page evidence, exact configuration mapping, natural keys and import-spec paths; apply only in disposable staging | Not implemented |
| Regression and report refresh | Run focused tests, report-impact/freshness, project-state and documentation-baseline generators in staging | Existing tools available; not yet orchestrated generically |
| Execution report retention | Preserve the exact executor output as a downloadable Actions artifact for audit/recovery | Implemented in PR #1153; 90-day retention, not a permanent repository receipt |
| Artifact receipt | Produce a manifest with exact file list, SHA-256, source identities, package ID, base SHA and staged result SHA | Not implemented generically |
| Package publication primitive | Validate a versioned package manifest, exact paths/base/commit and quality receipt; optionally push a package branch | Existing reusable package_workflow.py + package_publish.py already implement local manifest/receipt/commit/push safeguards |
| Privileged publisher | Independently validate the immutable artifact and current main SHA, create a package branch, commit only allowlisted paths and open a PR | Existing Stepway-specific write-back still hard-codes importer sequence, artifact name, ten-file allowlist and PR identity inputs; generalization remains outstanding |
| CI supervisor | Dispatch required checks for exact PR head, classify failures, retry only safe transient failures with bounded attempts | Missing-dispatch controller implemented; recovery classifier/retry not implemented |
| Merge supervisor | Merge only after all six required checks pass on the exact current head, current base, zero-behind and clean mergeability | Implemented in AE workflow; pending exact-head CI and first eligible production merge |
| Evidence interpretation | Preserve source/page/configuration context and uncertainty; escalate ambiguous mappings | Human/assistant-assisted; no secured model endpoint in Actions |

## Safe import and publication contract (required before enabling writes)

A future package import manifest must be declarative and package-scoped. It must not contain executable commands. Each operation must identify a supported importer type, a repository-relative import-spec path under the package's own directory, the source code and source hash, the exact page/evidence receipt, and the expected target master tables.

The trusted executor will map importer types to fixed commands. It must reject:
- unknown package IDs or kinds;
- inactive/complete packages;
- absolute paths, traversal, symlinks or files outside the package scope;
- unregistered importer types or arbitrary command arguments;
- missing/mismatched source SHA, page receipt or configuration mappings;
- duplicate natural keys or already-imported facts;
- any proposed value marked NC, ambiguous, inferred or semantically deferred;
- changed main/base/head identity during staging or publication;
- artifacts containing paths outside the package's explicit output allowlist.

All writes must occur in a disposable staging checkout first. The runner must execute the importer's `--verify`/check mode, focused tests, report impact/freshness, project-state and documentation-baseline checks. A privileged publisher must revalidate exact artifact hashes and current main before creating a PR. It must never write directly to `main`.

## Boundaries that cannot be hidden

GitHub Actions cannot call the reasoning process in this ChatGPT session. A fully model-driven source-reading worker would require a separately provisioned model endpoint, credentials, data handling controls and explicit budget/security policy. Do not invent such an endpoint or use TinyFish. Until then, source interpretation and ambiguous evidence decisions remain in the assistant/maintainer layer; AE should automate deterministic acquisition, validation, import staging and publication around those decisions.

The current cennik package has unresolved semantic/source deferrals. The first executor is therefore deliberately read-only. Do not turn the six existing `--check` importers into `--apply` operations: those importer contracts represent already-imported historical/current catalogue data and are not an approved manifest for new facts.

## Acceptance criteria

- [ ] The corrected contract passes on Python 3.10, 3.13 and 3.14.
- [ ] Post-merge AE run on main reports `preflight_success` for the active current-cennik package, with the six-family runner's actual result visible in logs and run summary.
- [ ] The runner does not re-render or re-extract any retained PDF pages.
- [ ] A separate manifest-driven staging runner has positive and negative tests for idempotency, exact source/config mapping, path containment, source hash, output allowlist and duplicate prevention.
- [ ] A separate privileged publisher validates artifact provenance and current main SHA before creating a PR.
- [ ] Exact-head CI supervisor and automatic merge use the six required checks; branch protection remains unchanged.
- [ ] End-to-end recovery is tested with injected importer, report-freshness, CI and stale-base failures.

## Current rollout

The active-package routing correction is merged and production-verified (PR #1151; run #50517006829). The existing Stepway runner demonstrates a safe two-stage pattern: read-only PR validation and disposable staging, immutable tar/hash manifest, then a separate privileged write-back that rechecks PR/main/run/artifact identities. Phase 3 should generalize this proven pattern rather than create a parallel publisher. Do not describe AE as fully autonomous until the generic manifest-driven runner, publisher and exact-head supervisor acceptance criteria above have been demonstrated in production.


## Disposable manifest staging increment — 2026-12-19

The new `.github/workflows/dkb-ae-manifest-staging.yml` workflow adds a generic, manually dispatched, read-only staging boundary. It accepts an open same-repository PR number and a package-scoped manifest path, requires the PR to target the exact current main SHA, checks out the immutable PR head without write credentials, copies it into runner-temporary staging, and invokes only the trusted plan-mode executor. It then emits a JSON execution receipt plus provenance containing PR/head/base identities, manifest SHA-256, receipt SHA-256, package ID and operation count. The two receipts are uploaded as a 90-day artifact.

This workflow deliberately does not apply data, mutate the PR branch, create a commit, or publish a PR. It is the generic staging/provenance foundation; approval-gated apply and privileged artifact write-back remain separate increments. The manifest must already exist in the PR and pass the strict source/evidence validator.

## Trusted importer execution increment — 2026-12-19

PR #1156 merged the strict package-scoped manifest validator (merge commit `b7a28fa5a65bb6d56eecdade94743ddd4edfae89`). The next increment adds `tools/dkb_ae_import_executor.py` and the `ae-import-execute-plan` CLI.

The executor validates the manifest first, then invokes only the fixed trusted `import_configuration_values.py` adapter in its default plan-only mode. It never accepts a command from the manifest and never passes `--apply` or `--verify`. It records complete stdout/stderr, exit code, package and manifest identity, and before/after SHA-256 of the master configuration-values CSV. Any importer failure or master-file mutation fails the execution. Tests cover the fixed non-apply invocation and failure propagation.

This is the first actual trusted importer execution path, but it is intentionally not an import publisher: it does not yet create a disposable Git staging checkout, apply approved changes, create an immutable artifact, or publish a PR. Those remain explicit Phase 3 acceptance criteria. No production data was imported by this increment.

## Approved staged apply adapter (2026-12-19)

The trusted importer executor now has a separate `--apply-approved` mode. It is
not the default: invocations without that flag remain read-only plan executions.
The apply mode requires both an expected manifest SHA-256 and an exact
package-bound confirmation value:

`APPLY:<package_id>:<manifest_sha256>`

Before any importer is called, the executor hashes the manifest, compares it
with the explicitly supplied digest, validates the manifest and checks the
confirmation value. It also refuses to apply unless it is running in GitHub
Actions dispatched from `refs/heads/main`, the staging root matches the
workflow-provided path, and the staging directory contains the exact
package/hash-bound `.dkb-ae-staging.json` marker generated by the trusted
workflow. It then invokes only the fixed registered
`configuration_values` adapter with `--apply`, followed by a separate
`--verify` pass for every operation. The receipt records the manifest digest,
approval confirmation, master-data hashes, complete importer outputs and
confirms that publication was not performed.

This is an execution primitive, not yet an end-to-end privileged workflow.
It must run only in a disposable staging worktree created by the main-trusted workflow; direct/local and PR-branch execution are rejected. A failed operation can leave
that temporary worktree partially changed; the caller must discard it rather
than publish it. The next increment must provide a main-trusted,
approval-gated workflow that creates staging from trusted main code, runs the
approved package there, and hands the resulting immutable artifact to the
existing package publication safeguards. No package has been applied by this
change, and no master CSV in main was modified.


## Main-trusted approved import workflow — 2026-12-19

PR #1159 merged the package/hash-bound apply-and-verify executor (merge
commit `c99609bd1fa8f0b5c21c6424c6e5ef00da8add0b`). The next workflow
increment adds `.github/workflows/dkb-ae-approved-import.yml`:

- It can run only from `main`, checks out trusted main code with
  `persist-credentials: false`, and grants only `contents: read`.
- The manifest must already be committed to main. Dispatch inputs bind the
  package ID, exact manifest SHA-256 and literal
  `APPLY:<package_id>:<manifest_sha256>` confirmation.
- It copies the repository to runner-temporary staging, creates the exact
  package/hash-bound marker, invokes only the fixed trusted executor, then
  requires successful apply and per-operation verification.
- It uploads the execution receipt, provenance and resulting configuration
  values, value-ranges and catalogue-prices CSVs as a 90-day artifact. It does not write to main, push a branch,
  or publish a PR. Publication remains a separate protected step and must
  independently validate the artifact and current main SHA.
- Any failed run must be treated as disposable; no artifact is uploaded unless
  apply and verification both succeed.

This workflow is an explicit manual approval gate, not autonomous approval.
No production package has been run through it yet. The workflow must pass the
repository's exact-head required checks before merge; its first real execution
must use a reviewed source-backed manifest already merged to main.


## Verified approved-import write-back — 2026-12-19

PR #1160 merged the main-trusted, approval-gated apply workflow as
`014789f764b94e01b1c615c14ef21cddc332b6e9`. This follow-up adds
`.github/workflows/dkb-ae-approved-import-writeback.yml`, a separate
privileged publication boundary:

- It runs only from main and independently checks the exact successful
  approved-import run, workflow path, artifact ID/name, package ID, recorded
  main SHA and current main SHA.
- It downloads the immutable artifact and accepts exactly three files:
  execution receipt, provenance JSON and the configuration-values master CSV.
  It rejects extra paths, traversal, missing files, duplicate names and
  mismatched receipt/provenance/master SHA-256 values.
- It requires the receipt to report successful apply-and-verify, actual master
  writes and no publication; the provenance must bind the same repository,
  run, main commit, package and manifest digest.
- It checks out that exact main revision, transfers only the verified master
  CSV, regenerates canonical project state/documentation, runs focused
  importer-spec tests and repository freshness/impact checks, then creates a
  dedicated branch and PR. It never writes directly to main.
- The six required PR checks and existing branch protection remain the final
  merge gate. No automatic merge is introduced by this workflow.

This composes the proven Stepway two-stage trust boundary with the new AE
executor, while keeping the artifact data-only. The existing
`package_publish.py` is not invoked because its version-1 package manifest
contract is different from the source-backed AE import manifest; forcing the
two incompatible contracts together would weaken rather than improve
validation. Reuse remains appropriate after a compatible package manifest
and quality receipt are produced.

The end-to-end import/publish path is not yet production-proven: no reviewed
source-backed import manifest has been applied. The write-back workflow itself
must pass exact-head required checks before use.


## Trusted catalogue-price adapter — 2026-12-19

The AE source-backed manifest now supports the `configuration_prices` importer type. Its fixed adapter is `tools/import_configuration_prices.py` and its only target is `data/master/configuration_prices.csv`.

- The importer accepts strict JSON specifications for Polish PLN `catalog_gross` catalogue-price observations only. It validates canonical positive integer amounts, ISO dates, exact existing configuration identities, registered Polish source identity, archived-source SHA-256 and exact printed-page text evidence.
- It provides read-only plan, explicit apply and exact verify modes. New rows are appended atomically; conflicting natural keys and duplicate/unsupported facts fail closed. Review date, printed page and source text are retained in row notes.
- Manifest validation uses the canonical price-spec parser; the executor maps only the fixed importer and target table. No arbitrary commands or target paths are accepted.
- Approved-import artifacts now contain five exact files: receipt, provenance, configuration values, configuration value ranges and configuration prices. Protected write-back verifies hashes for all three master tables and opens a PR; it does not write directly to main.
- Focused regression tests cover price plan/apply/evidence, manifest validation and fixed executor routing. Canonical automated test baseline is 2,148.

This is a new trusted adapter, not proof of a production import. No real catalogue-price manifest has yet been applied through the full AE chain. The first production proof remains apply → verify → artifact → protected write-back PR, using a genuinely missing source-exact current-cennik fact; do not duplicate any of the 75 already reconciled catalogue-price facts.


## Trusted equipment-availability adapter — 2026-12-20

The AE source-backed manifest now supports `configuration_attribute_availability`, routed only to `tools/import_configuration_attribute_availability.py` and `data/master/configuration_attribute_availability.csv`.

- Specifications are strict JSON with exact configuration, canonical attribute, one of the active availability states (`standard`, `optional`, `not_available`, `unknown`, `package`), source code and source-text evidence per row.
- The importer verifies that each source belongs to the six-entry `current_sources` list in `data/source_intake/official_cennik_source_priority_20261215.json`, and that its registry date, path and SHA-256 match. Historical cenniks, brochures, configurator snapshots and standalone configuration PDFs are rejected.
- Exact source-page text, active configuration/attribute/status, source-to-configuration relationship, duplicate/natural-key conflict and append-only ID checks are mandatory. Plan is read-only; apply appends atomically; verify is idempotent.
- Approved-import artifact and protected write-back now include the availability CSV as a sixth exact artifact member, with provenance SHA-256 validation and a fixed master-table install path. No direct write to `main` is introduced.
- Seven regression tests were added across importer, manifest and executor, including approved canonical cennik archive paths. Canonical automated test baseline: 2,155.

This expands the trusted adapter set but does not prove a production import. No real current-cennik availability manifest has yet been applied end-to-end. Use only a genuinely missing, exact current-source observation; do not duplicate the 11,387 existing availability rows.


## Verified importer expansion and AE run — 2026-12-20

The status above is superseded by the verified changes below. PRs #1163, #1164 and #1165 are merged to main (current checkpoint SHA `9c9750f7813e5d71a19359ec79b231a6e5076785`):

- The trusted manifest registry and executor now support four fixed importer classes: `configuration_values`, `configuration_value_ranges`, `configuration_prices` and `configuration_attribute_availability`. Each maps to one fixed importer and one fixed master CSV; manifests still cannot provide executable commands.
- Approved staged apply tracks all four master tables. PR #1165 corrected the availability-table omission in the apply hash map and added a regression test. Canonical baseline is 2,156 tests.
- The approved-import artifact and privileged write-back allowlist now cover receipt, provenance and all four master CSVs, with SHA-256 checks before PR creation. Write-back remains PR-based; no direct main write is permitted.
- AE scheduled run #93, [run 50557711862](https://github.com/xbodzio7/Dacia-Knowledge-Base/actions/runs/50557711862), completed successfully on main SHA `9c9750f7813e5d71a19359ec79b231a6e5076785`. Its job executed the canonical task and completed the fixed dispatch/supervisor steps. This verifies orchestration, not a real source-backed data import.
- The current six-family cennik package remains a read-only reconciliation task. Existing evidence and imported rows are reused; the last targeted audit found no additional unambiguous current-cennik facts ready for import. No PDF pages were re-extracted or rendered in this increment, and no master records were added.

### Corrected remaining Phase 3 work

1. Generate or validate declarative import manifests from already-retained, exact source evidence and reviewed candidate ledgers. Keep semantic interpretation and ambiguous mappings outside deterministic automation; do not fabricate an LLM endpoint or use TinyFish.
2. Generalize the existing approved-import/write-back workflow so artifact allowlists and master hashes are derived only from the fixed trusted importer registry, not duplicated hard-coded workflow lists. Preserve exact package/source/page evidence checks and staging isolation.
3. Add a genuine end-to-end test using a reviewed, source-backed manifest: plan, approved staged apply, verify, immutable artifact, privileged PR write-back, six exact-head checks and merge. Until this succeeds, AE is not production-complete.
4. Add bounded CI failure classification/recovery and exact-head merge supervision without changing branch protection.

The current state is therefore: four trusted adapters and protected write-back plumbing are implemented; production orchestration is verified; automatic source-backed manifest generation, generic publisher integration and a real end-to-end import remain incomplete.

## Deterministic package manifest builder — 2026-12-20

Added `tools/dkb_ae_import_manifest_builder.py`. It compiles a package-scoped `import-plan.json` into the strict `import-manifest.json` contract by invoking the canonical parser for each trusted importer. It derives configuration codes and source identity from the parsed spec, computes the source SHA-256 from the repository file, derives target tables from the single trusted importer registry, and requires a package-contained reviewed evidence receipt. It validates the completed manifest with the existing strict validator before retaining it. Existing manifests are never overwritten. The builder is deterministic infrastructure only: it does not interpret PDF semantics, execute importers, or mutate master data. Three regression tests cover derived fields, source/evidence mismatch and overwrite protection. The test baseline is now 2,159; exact-head CI remains the acceptance gate. The generic `.github/workflows/dkb-ae-manifest-staging.yml` now accepts either a package `import-plan.json` or an existing `import-manifest.json`. In plan mode it builds and validates the manifest in disposable runner-temporary staging before invoking the trusted plan-only executor; the generated manifest is included in the immutable provenance hash. This removes the prior manual manifest-assembly step from the staging path without granting the workflow write credentials or performing a master-data import.


## Exact-head automatic merge supervision — 2026-12-20

The AE GitHub workflow now includes a guarded squash-merge supervisor after PR validation discovery. It considers only open, non-draft, same-repository PRs targeting `main`. Before merge it re-fetches the PR and current main, requires the PR base SHA to equal current main, compares current main to the exact PR head and requires zero commits behind, checks all six required check runs on that exact head for completed/success, and requires GitHub mergeability to be explicitly `true` with state `clean`. The merge request includes the exact expected head SHA, so a concurrent head update is rejected.

The workflow permission scope is elevated only to the permissions needed for this authorized action (`contents: write` and `pull-requests: write`); existing Actions write permission remains for missing-gate dispatch. It does not modify branch protection or rulesets, update stale branches, merge drafts/forks, or retry failed checks. GitHub policy or merge-queue constraints remain authoritative and cause a safe skip/failure report.

This implementation is pending exact-head CI and a first eligible production observation. It is not yet claimed production-verified.

## Canonical baseline failure recovery — 2026-12-20

AE now detects completed failures in either canonical generated-baseline check on eligible open PRs and automatically dispatches the existing Baseline Repair workflow from trusted `main`. Eligibility requires a non-draft same-repository PR targeting `main`, exact current base SHA, zero commits behind, and the latest matching failed check on the exact PR head.

The repair workflow records PR number and target SHA in its run name, verifies PR identity/base/head before generation and again before write-back, runs the canonical project-state and documentation generators, checks both outputs read-only, and writes only the six managed baseline files. It then explicitly dispatches Quality and Repository Baselines for the repaired head. AE suppresses duplicate attempts for the same PR/head pair, avoiding repeated repair loops.

The safety boundary is unchanged: no source/master data, PDF evidence, arbitrary analytical reports, branch protection or required-check policy is modified. Required checks remain mandatory and exact-head merge supervision remains the only merge path. Implementation is pending exact-head CI and a first production-observed recovery.


### Event-driven baseline recovery trigger — 2026-12-20

The scheduled AE cadence did not produce a post-merge observation after the baseline-recovery implementation landed. To avoid depending on a delayed or missing cron invocation, AE now also listens for completion of the `Repository Baselines` workflow. It runs the recovery scan only when that workflow concludes `failure`. The event-driven path skips the Python/preflight planner and unrelated fixed render dispatches, while preserving exact current-main base checks, zero-behind comparison, exact-head failed-check verification, the one-attempt-per-PR/head guard, and the existing six-file protected write-back workflow. Successful baseline runs do not recursively invoke recovery. This is pending exact-head CI and the first actual repair observation; it is not yet production-verified.


## Registry-derived protected write-back hardening — 2026-12-20

The approved-import and protected write-back workflows derive the primary and per-table master CSV hash paths from tools/dkb_ae_trusted_importers.IMPORTER_REGISTRY. The write-back validator no longer hard-codes the configuration-values filename, and its success receipt reports the dynamic artifact member count rather than assuming six files. Two regression tests guard these contracts.

The previous replacement PR was stale after event-driven baseline recovery merged. The change is recreated on a fresh branch from current main. Canonical baseline drift is deliberately retained to verify that event-driven Baseline Repair detects and repairs the exact PR head. No master data, PDF files, branch protection or required-check settings are changed.


## 2026-12-20 — Repository-scoped GitHub App credentials for trusted write-back

- Added the shared composite action `.github/actions/dkb-automation-token/action.yml`. When the two owner-configured repository secrets exist, it mints a short-lived GitHub App installation token restricted to `xbodzio7/Dacia-Knowledge-Base`; until then it explicitly falls back to `GITHUB_TOKEN` and emits a warning.
- Integrated the helper into Baseline Repair, AE approved-import write-back, AE automatic protected-write-back dispatch, and verified Stepway artifact write-back. Push/PR/dispatch operations use the App token; independent read-only apply/artifact verification continues to use `GITHUB_TOKEN` where practical.
- Minimum App permissions derived from the current workflow API calls: Metadata read (GitHub-required), Contents read/write, Pull requests read/write, Actions read/write. Checks, Workflows, Administration, Issues and organization permissions are not requested.
- The helper requests a narrower installation-token subset per job: Baseline Repair and Stepway receive Contents write + Pull requests read + Actions write; approved-import publication receives Contents write + Pull requests write; automatic publisher dispatch receives Actions write only. The App installation is granted the union, while individual tokens remain least-privilege.
- Stepway write-back checks out the PR branch with `persist-credentials: false`; its App token is available only in the trusted inline push/dispatch steps, not to importer or Python code loaded from the PR branch.
- The App must be installed only on the DKB repository. Required repository secrets: `DKB_AUTOMATION_APP_ID` and `DKB_AUTOMATION_APP_PRIVATE_KEY`. No installation ID is needed. Setup instructions are in `project/GITHUB_APP_AUTOMATION.md`.
- Added regression coverage in `tests/test_dkb_github_app_token_contract.py` for the pinned token action, repository scope, least-privilege permission set, explicit fallback, and integration into all four write paths.
- Status: implementation is on a review branch; required CI has not yet run. The owner has not yet created/configured the App secrets, so runtime continues to use the warned fallback until setup is complete. End-to-end proof that PR-triggered workflows no longer require approval is still pending.
- No branch protection, required-check list, master data, source PDFs or historical evidence were changed.


## GitHub App event-propagation hardening — 2026-12-21

Two remaining trusted write paths now use the shared repository-scoped token helper rather than creating a second token implementation:

- `.github/workflows/dkb-autonomous-engine.yml` requests only `Pull requests: write` for the final exact-head merge API call. PR discovery, current-base comparison, required-check reads and workflow dispatches continue to use `GITHUB_TOKEN`.

The AE merge token is intended to let GitHub recognize the final merge as App-authored, allowing downstream events to run instead of being suppressed as they can be for `GITHUB_TOKEN` writes. Coverage Refresh is deliberately excluded: its push-triggered workflow definition and reconciliation code come from the pushed branch, so even a step-scoped App token would be unsafe. It remains on `GITHUB_TOKEN` until a separate trusted-main publisher validates the exact source run, artifact and branch before writing. This remains pending exact-head required CI and a production observation after the owner configures the App. It does not bypass approval policies for untrusted PRs, alter branch protection, or relax any required check.


## 2026-12-22 — Persistent local Ollama worker (implementation branch)

A first persistent local execution worker is being added as the local counterpart to the trusted AE coordinator. It deliberately composes the existing semantic batch runner rather than creating a second extractor or importer.

- `tools/dkb_local_ollama_agent.py` polls a local JSON task inbox, validates a strict task schema and root-contained paths, invokes only the existing `dkb_ollama_batch_runner.py`, and stores durable task state.
- Per-page candidate files remain immutable. If the process or model fails part-way through, a later attempt reuses already verified page outputs and resumes missing pages.
- A task is marked complete only after the worker independently checks every non-empty page output's source code/SHA, page number, input-text SHA-256, candidate-list shape, candidate-only flag and no-master-write flag.
- Retries are bounded to three attempts with exponential backoff. The model and endpoint remain the existing local-only `qwen2.5:7b-instruct` / loopback Ollama configuration.
- `Install-DKBLocalOllamaAgent.ps1` registers a current-user Windows Scheduled Task at logon; the launcher retains progress in `agent-logs/worker.log`. No administrator rights, self-hosted GitHub runner, public Ollama endpoint, TinyFish, GitHub credentials or paid service are needed.
- The Striker package builder now includes the worker and an explicit eight-page task template. The worker's output directory is the existing `candidates` folder, preserving the ability to reuse prior local page outputs when the package is extracted over the existing folder.
- Safety boundary: local worker outputs remain candidate-only and review-only. It cannot create import specs, call the AE importer, publish GitHub changes or write master data.
- **Not yet implemented:** trusted AE publication of tasks into the local inbox and a provenance-bound return channel for candidate outputs. Those are the next integration increment; do not describe the local worker alone as full end-to-end autonomy.
- Acceptance: focused worker tests, all six required exact-head checks, successful package rebuild, then one owner-side installation and page-level runtime observation. Existing source text is reused; no PDF extraction/rendering is introduced.


## 2026-12-22 — App-authenticated trusted workflow dispatch

The trusted-main AE coordinator now uses the shared repository-scoped GitHub App token helper for workflow dispatch and the associated PR/workflow discovery API calls. The dispatch token is restricted to Actions write, Contents read and Pull requests read. If the App secrets are absent or token minting fails, the dispatch job fails closed instead of silently falling back to `GITHUB_TOKEN`. This avoids event suppression associated with `GITHUB_TOKEN`-initiated writes and makes the automation identity explicit.

The existing separate merge token remains restricted to Pull requests write and retains exact-head validation. No branch protection, required-check policy, source evidence, importer gate or master data is changed. GitHub approval requirements for untrusted forks/contributors remain in force; this change does not globally disable approvals and does not guarantee that manually-created PRs outside the App-backed path are approval-free.

A regression test asserts the token helper, least-privilege scope, fail-closed mode and replacement of all six trusted AE dispatch-script GITHUB_TOKEN uses. Acceptance remains exact-head required CI plus a production observation showing App-authenticated downstream workflow dispatch. The first App-authenticated dispatch observation is pending merge and post-merge run.


### Local worker bootstrap follow-up (2026-12-22)

The first owner installation confirmed the scheduled worker starts. A packaging review found that the installer did not copy the included Striker task template into the inbox, leaving the worker idle until a task was manually placed there. The installer now seeds that task only if absent and preserves existing inbox work. The updated package must be installed/re-run once to start the first Striker task; no PDF extraction is repeated.


### Local worker inbox packaging verification correction (2026-12-22)

The built package already contains `agent-inbox/striker-my26.json`, and the worker scans all JSON tasks in that directory. The prior installer change that attempted to copy a second task from a missing template was based on an incorrect assumption and is being reverted. No second install is needed merely to seed the task. Runtime progress must be checked in the owner's `agent-logs/worker.log`.


### Provenance-bound candidate triage — canonical domain and duplicate checks (2026-12-23)

The review-only Ollama candidate triage now separates candidate domains before attribute matching: technical specifications; equipment; equipment availability; catalogue pricing; leasing/finance terms; promotions; warranty statements; and unclassified statements requiring domain review. Commercial, finance, promotion and warranty candidates are not routed into technical/equipment attribute matching. This is classification for review only, not a financial or warranty importer.

Attribute-label normalization is Unicode-aware (including Polish diacritics and punctuation) but remains exact after normalization; it does not use fuzzy or token-subset matching. The existing `data/master/attribute_aliases.csv` is read as a controlled legacy-code map, and matching legacy observations are checked together with the canonical attribute code. New observations remain prohibited under legacy alias codes.

For sources linked to multiple configurations, the triage does not guess which configuration a candidate belongs to. It can identify a verified no-op only when the exact candidate value already exists for every linked active configuration. It separately reports partial coverage, conflicts and unresolved configuration assignment. Every status remains review-only: zero importable candidates, no import specs and no master writes.

The Striker package now includes the legacy attribute-alias registry in its read-only master snapshot. Polish display-label synonym mappings are deliberately not invented: add them only from an exact candidate label plus its source quote and a verified one-to-one semantic contract. The 130 existing Striker candidates and their generated page reports are not regenerated by this code change.


### Verified Striker label aliases and conservative value matching (2026-12-23)

The canonical triage now consumes a source-scoped registry at data/source_intake/attribute_label_aliases.csv. It contains 45 exact Polish field-label mappings for the Striker MY26 price list: 26 technical/vehicle labels and 19 equipment labels. Every mapping is source-scoped, points to an active canonical attribute and remains review-only; composite or OCR-corrupted values are not automatically normalized into importer facts.

Generic Ollama labels such as price, technical_specification, equipment and availability are treated as placeholders rather than attribute names. Generic price candidates use only the local text surrounding their exact value to distinguish catalogue prices from monthly rental amounts; unrelated financing/warranty text elsewhere on the page cannot reclassify a catalogue price. Numeric comparison accepts a single unambiguous scalar across thousands separators and decimal comma/point, but deliberately refuses composite/range values. For multi-configuration sources, differing per-configuration values are not treated as conflicts unless duplicate rows within one configuration disagree; partial exact coverage is reported separately.

Mappings intentionally remain absent for compound feature statements, ambiguous colour/upholstery labels, generic model text, display/trunk marketing claims, and multi-value table cells whose per-trim/configuration association is not yet resolved. These remain review items, not missing facts by assumption.


### Striker source-scoped alias and triage package — merged 2026-12-23

PRs #1230 and #1231 are merged. The final main SHA is `70f997541a13374ee0a9987ab8402f58900c9565`; exact-head Quality and Repository Baselines passed. The post-merge Striker package build passed (run `51284024229`) and produced artifact `17642140811` (SHA-256 `f8ba03c6ed75359c49452f6d45e2246c650d1f716e55cb3a41c2a6a6deb22c96`). The package includes 45 exact source-scoped Polish label aliases, the legacy attribute-code alias registry, verified source receipt and retained page texts. Candidate generation is complete and must not be repeated. Triage remains review-only; the next step is to run the new deterministic triage against the original owner-confirmed local candidate files, preserving them unchanged. A separate workspace candidate set failed SHA comparison against the archived triage reports and was not used.


### Striker corrected canonical triage — 2026-12-23

PR #1233 is merged as `0eda378845a559529e5734b3eb76adc0fea5965b`. Exact-main post-merge Quality, Repository Baselines and Striker package-build runs all passed (`51288339717`, `51288339946`, `51288339806`). The latest package artifact is `17643756392` (246,509 bytes; SHA-256 `73fdd0654c89b34f5816e903b7f73b552779ac9f23eaf2b7ef337192b7bf24ba`).

The corrected batch triage processed all 130 Striker candidates on seven non-empty pages with verified source/page-text receipt. Original owner-side candidate JSON bytes were not available in the execution container; candidate JSON was reconstructed from the retained seven page reports using only stored candidate IDs, labels, values, kinds and exact source quotes. Exact quote/value membership was rechecked against retained page text before the canonical runner, which independently verified source identity, receipt, page hashes/sizes, source registration and safety contract. Reconstructed file hashes are new and are not byte-identical to the original candidate files. No Ollama generation, PDF extraction/rendering, master mutation or import-spec creation was performed.

Corrected statuses: 1 already present; 19 partially present across multiple configurations; 43 requiring configuration review; 28 requiring attribute review; 18 domain review; 12 catalogue-price review; 3 availability review; 3 finance review; 1 promotion review; 2 warranty review. There are zero `existing_value_conflict` statuses after PR #1233. The two previously reported conflicts were false positives: candidate values were not explicitly assigned to one configuration, while the master legitimately contains multiple per-configuration observations. They now remain in configuration review rather than being labelled conflicts.

All 130 remain review-only: `importable_count=0`, `import_spec_created=false`, `master_data_mutated=false`. Do not equate 43 configuration-review plus 19 partial-coverage candidates with missing facts. Next engineering/data task is a deterministic parser for the printed trim-column boundaries on pages 4–6, followed by exact natural-key comparison against the Striker master. Composite/OCR-corrupted values and unmapped labels remain deferred; no inference or writes.


## 2026-12-23 — Striker pages 4–6 prior-coverage audit (no-repeat correction)

- Recovered the original verified source-text artifact `14963738199` from successful origin run `45487054378`. The downloaded ZIP SHA-256 exactly matches the GitHub artifact digest `058dd3f3708ab4f887d4f0d0997837dae3952fbc6e093db147482fb448b09a5c`; it remains unexpired and contains the retained page text. No PDF extraction, rendering or Ollama generation was repeated.
- Reconciled the proposed page-4/5/6 parser against existing current repository reports and import artifacts. **Do not re-parse these pages as new data:** page 4 equipment matrix is already represented by 682 availability observations (514 standard, 82 unavailable, 4 optional, 82 package-only) across 11 configurations and 62 attributes; page 5 already has 11 commercial items and 121 configuration mappings, including seven literal `P` states kept unknown; page 6/7 technical review already records 453 scalar observations and 21 bounded ranges, including the later additions for standing-kilometre, minimum running-order mass and folded-seat cargo volume.
- Therefore the earlier proposed generic “deterministic extraction from pages 4–6” would duplicate completed work. The 130 Ollama candidates must be cross-referenced to these existing imports/reports before considering any gap. The canonical triage result remains review-only (zero importable candidates, zero master writes); its 43 configuration-review and 19 partial-coverage statuses are not missing-fact counts.
- Remaining page-6 exclusions already documented and still not to be inferred: hybrid 155 CO₂ `95/96` applicability; tyre-size-to-trim fitment; interior diagram values with unexplained asterisks/endpoints; and any unmodeled 1000 m/NC semantics. Page 7 vector-dimension evidence has already been visually reviewed and imported where semantics are exact.
- Next Striker action: build a candidate-ID-to-existing-report/import crosswalk from the preserved triage reports and canonical import files; isolate only candidate facts that are both source-explicit and absent from the correct configuration natural key. If no such facts remain, close the Striker candidate batch as no additional safe import and resume the portfolio-level current-cennik missing-data queue. No candidate regeneration, PDF work, or master mutation.


### PR #1236 and AE import-path capability audit (2026-12-23)

PR #1236 merged as `e50c1073fef948795d08255efe528d80726ecdfe` after exact-head Quality and Repository Baselines passed. Its documentation correction records that Striker pages 4–6 are already covered by existing imports and that the 130 candidate batch must be cross-referenced to existing master natural keys rather than re-parsed.

A direct code audit confirms the protected AE import executor is already implemented: package-scoped manifest validation, read-only plan, explicit package+manifest-hash-bound approved apply, post-apply verification, immutable artifact/provenance receipt, and a separate protected publisher that revalidates the successful apply run, artifact digest, exact main SHA and every registered master CSV hash before opening a write-back PR. No duplicate importer is required.

The remaining integration increment is the local worker transport: trusted AE task publication to the local Ollama worker and provenance-bound candidate-result submission back to AE. The local worker intentionally has no GitHub credentials and cannot write master data; Ollama remains loopback-only. Do not add a public endpoint or embed repository credentials in the worker. Until a secure owner-approved transport exists, results remain owner-supplied review artifacts.

The owner-confirmed Striker local task is complete (2 attempts, 130 candidates). Canonical triage is also complete: 130 candidates, provenance verified, zero conflicts, zero importable candidates, zero import specs and zero master mutations. Do not rerun the task, Ollama or PDF extraction. Continue six-family current-cennik residual reconciliation without repeating existing source evidence.


## Local GitHub Device Flow authentication foundation — 2026-12-23

The first local-transport increment adds `tools/dkb_github_device_auth.py`
and focused tests. It uses the GitHub App's public Client ID and OAuth Device
Flow with `offline_access`; it does not use or distribute the App private key
or client secret.

- The helper requests a device code, displays the one-time verification code,
  polls at GitHub's supplied interval, handles `authorization_pending`,
  `slow_down`, denial and expiry, and requires both expiring access and
  refresh tokens.
- The token pair and expiry metadata are protected with Windows DPAPI for the
  current user. Refresh rotates and atomically replaces both tokens; secrets
  are never printed or written to task JSON or Ollama input.
- The helper provides explicit login, non-disclosing authentication check and
  local logout commands. A refresh-token expiry/revocation fails closed and
  requires a fresh device authorization.
- `project/DKB_LOCAL_GITHUB_DEVICE_FLOW.md` documents the local setup.

This is only the authentication foundation. It does not yet publish trusted AE
tasks, retrieve task input artifacts, submit worker results or open result PRs.
The local Ollama worker remains credential-free. The next increment must add a
separate transport process that uses the protected token to access only the
installed DKB repository, validates task/source hashes and publishes immutable
candidate receipts to an isolated branch/PR. The AE must independently validate
the returned provenance before canonical triage. No existing task was requeued,
no Ollama run was started, and no master data was changed.


## Local AE task and result transport — 2026-12-23

PR #1238 merged the Device Flow authentication foundation after all six
required checks passed on its exact head. The follow-up transport branch adds
`tools/dkb_ae_github_transport.py`, a separate credential-bearing process;
the Ollama worker remains credential-free.

- Task discovery accepts only named task artifacts attached to a completed,
  successful workflow run whose head branch is the repository's `main`.
- Fetch verifies the GitHub API archive digest before opening the ZIP, rejects
  unsafe paths, symlinks, duplicate members and unexpected files, validates
  the canonical source receipt, and checks every retained page-text hash and
  byte size before creating a local inbox task.
- Result submission requires a completed worker state, exact expected
  candidate-file inventory, source identity, candidate-only safety flags and
  page-level input-text hashes. It creates immutable Git blobs/tree/commit on
  a new task-specific result branch and opens a PR; it never writes master
  data, creates import specs or invokes an importer.
- The result receipt records the original trusted workflow run, task artifact
  digest, source identity, candidate inventory and review-only status.

The local artifact consumer and result PR publisher are implemented in the
transport branch, but the trusted AE task-artifact producer is not yet
implemented. Therefore the end-to-end loop is not yet operational: there is
currently no trusted workflow publishing `DKB_AE_Local_Task_*` artifacts.
The next increment must add an idempotent main-trusted task publisher that
selects only an explicitly eligible package, includes the canonical source
receipt and retained page text, and uploads the exact artifact contract.
After that, exercise one safe non-Striker task end-to-end and require
independent AE provenance validation plus canonical triage before considering
any import. The completed Striker task must not be rerun.

## Trusted main-only local task producer — PR #1246 (2026-12-23)

PR #1246 adds the first trusted AE producer for the existing local Ollama transport:

- Canonical registry: `data/source_intake/dkb_ae_local_task_registry.json`. Only entries explicitly marked `ready` are eligible; the producer handles at most one task per run.
- Producer: `tools/dkb_ae_task_producer.py`. It validates the canonical verified source receipt against the active source registry, checks the exact successful main-branch origin run and linked unexpired artifact, downloads the original ZIP, verifies its GitHub API SHA-256 and byte size, rejects unsafe archive members, and checks every retained page-text hash/size before assembling the strict worker task bundle.
- Workflow: `.github/workflows/dkb-ae-local-task-producer.yml`. It runs only from trusted `main` on a 10-minute schedule, manual dispatch or relevant main push, with `actions: read` and `contents: read`. It uploads `DKB_AE_Local_Task_<task_id>` artifacts for the existing credential-free worker.
- Duplicate publication is suppressed by scanning the repository's artifact history. No arbitrary commands, model selection, shell content or master-data paths are accepted from the task registry.
- Regression tests cover the empty-registry no-op, registry identity validation, bundle assembly, exact source page reuse, digest mismatch, unexpected page-text entries and overwrite refusal.

**Current operational state:** the registry intentionally contains zero ready tasks. The completed Striker task `striker-my26-20261102` is not requeued; no PDF pages are re-extracted and no Ollama task is repeated. Thus the new workflow should complete as a successful no-op until a genuinely eligible source-backed task is explicitly registered. PR #1246 exact-head CI is pending; the producer is not yet production-verified.

This increment closes the trusted task-publication code path but not the complete agent loop. Still outstanding: independent AE intake of local result PRs, revalidation of the original task artifact and returned candidate receipt, canonical triage orchestration, and human review before any import. Candidate results remain review-only; no import specs or master writes are authorized by this producer.



## 2026-12-23 — Trusted local task producer post-merge verification

PR #1246 merged to main as `74c5854710a40a5e211c434aa39b67710eefa6cc`. Post-merge Quality run #51430034168, Repository Baselines run #51430034180, Autonomous Engine run #51430034237 and Trusted Local Task Producer run #51430034614 all completed successfully. The Quality jobs for Python 3.10, Python 3.13, Python 3.14 and Windows all passed. The producer's first main run was a safe no-op (`no_eligible_tasks`, `published=false`) because the canonical registry intentionally has no ready task. AE independently reconfirmed 75/75 comparable current catalogue-price facts across six active sources; no duplicate price import is warranted.

The producer closes trusted task publication, not the complete local-worker loop. The remaining integration is independent trusted-main intake of candidate-only result PRs, revalidation of the original task/source artifacts and returned candidate receipt, followed by canonical triage using the existing trusted triage tool. This must run without checking out or executing PR-controlled code, use read-only permissions, enforce a strict result-file allowlist and provenance/hash/size/page validation, and produce review-only reports. No import specs, master-data writes or automated approval are permitted. The empty task registry must remain empty until a genuinely source-backed unresolved task is identified. Do not rerun the completed Striker task, Ollama or any PDF extraction/rendering.


## 2026-12-23 — Trusted result-PR intake and canonical triage implementation

PR #1248 introduces `tools/dkb_ae_trusted_result_intake.py` and `.github/workflows/dkb-ae-trusted-result-intake.yml`. The workflow runs only on trusted `main` (result-submission `repository_dispatch`, an hourly recovery schedule, manual dispatch and relevant main pushes), checks out `main` only, and has read-only `actions: read`, `contents: read`, and `pull-requests: read` permissions. After publishing a result PR, the local transport sends a repository-dispatch wake-up; its payload is not trusted as evidence, and intake independently enumerates and validates open result PRs. The hourly scan remains as recovery if dispatch is unavailable. It never checks out or executes result-PR code and does not use `pull_request_target`.

For each open `ae-local-results/{task_id}` PR, the intake requires the canonical repository/head/base, exactly one commit with one parent ancestral to current main, a strict result-file allowlist, a valid candidate transport receipt and exact candidate inventory. It re-fetches the task artifact and original source artifact through GitHub APIs, independently checks successful-main run provenance, artifact IDs/names/digests/sizes, safe ZIP members, canonical source receipt and active source registry, full retained-page inventory, page-text SHA-256/byte sizes, and byte equality between task and source artifacts. Candidate payload hashes, page bindings, candidate counts and review-only safety flags are verified before the existing canonical triage function is called from trusted main code.

Outputs are retained as workflow artifacts only. The workflow does not create import specifications, modify master data, approve/merge result PRs or grant write credentials. Invalid result PRs are reported as rejected and are not triaged. The task registry remains intentionally empty; no end-to-end worker round-trip can be claimed until a real eligible source-backed task exists. The completed Striker task, Ollama outputs and PDF extraction/rendering remain strictly no-repeat.
