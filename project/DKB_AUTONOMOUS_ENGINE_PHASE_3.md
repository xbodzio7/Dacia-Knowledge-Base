# DKB Autonomous Engine — Phase 3: Controlled package execution

## GitHub App write-back token support — 2026-12-20

A repository-scoped GitHub App token is supported by the privileged workflows that push commits onto an existing PR branch or create an import PR:

- `.github/workflows/baseline-repair.yml` — `Contents: write` for the allowlisted baseline repair commit;
- `.github/workflows/verified-stepway-artifact-writeback.yml` — `Contents: write` for the verified artifact commit;
- `.github/workflows/verified-pdf-candidate-coverage-refresh.yml` — `Contents: write` for the generated coverage refresh commit;
- `.github/workflows/dkb-ae-approved-import-writeback.yml` — `Contents: write` and `Pull requests: write` for the verified import branch and PR.
- `.github/workflows/dkb-autonomous-engine.yml` — a separate `Pull requests: write` token is used only for the final exact-head merge API call; all PR/check reads and workflow dispatches continue to use the workflow-scoped `GITHUB_TOKEN`.

The action is pinned to `actions/create-github-app-token@64ab729a6294000f5aa4a4bc0b73d1f32bc45510` (v3.3.0). Tokens are restricted to repository `xbodzio7/Dacia-Knowledge-Base` and request only the permissions needed by the individual write-back job. The App itself needs the union of `Contents: write` and `Pull requests: write`; GitHub's mandatory `Metadata: read` is implicit. It does **not** need Actions or Checks permissions: read-only API calls and workflow dispatches continue to use the workflow-scoped `GITHUB_TOKEN`.

Configuration is optional until the owner creates and installs the App: repository variable `DKB_AUTOMATION_APP_ID` and repository secret `DKB_AUTOMATION_APP_PRIVATE_KEY`. If either is absent, workflows retain the existing `GITHUB_TOKEN` fallback. That fallback remains subject to GitHub's approval-required behavior for PR workflows triggered by a token-created PR/update; the App path is intended to remove that friction, pending a production observation. When an App token pushes a commit, explicit dispatch of the same PR checks is skipped to avoid duplicate runs; no-op baseline repairs still explicitly dispatch checks because no push event exists.

The read-only staging/generation jobs do not receive the App token. Existing exact PR/head/base/artifact verification, file allowlists, no-force-push behavior, branch protection and all six required checks remain unchanged. No credentials, App ID or private key are stored in the repository source.

**Status:** workflow support implemented on a PR branch; pending exact-head CI and owner-side App creation/installation/secret configuration. This is not yet a production-verified end-to-end App-token flow.


### Owner-side GitHub App setup (after this PR is merged)

Create the App under the personal GitHub account `xbodzio7`:

1. Open **Settings → Developer settings → GitHub Apps → New GitHub App**.
2. Name: `DKB Autonomous Engine` (if unavailable, use `DKB Autonomous Engine Automation`). Homepage URL: `https://github.com/xbodzio7/Dacia-Knowledge-Base`.
3. Disable **Active** under Webhook; no webhook URL, secret or subscribed events are needed.
4. Choose **Only on this account** for installation availability.
5. Under Repository permissions set only:
   - **Contents: Read and write**
   - **Pull requests: Read and write**
   - **Metadata: Read** (GitHub's mandatory permission)
   Leave all other repository, organization and account permissions at **No access**. Do not grant Actions, Checks, Administration, Workflows or Issues.
6. Create the App, generate a private key, then use **Install App** and install it only on `xbodzio7/Dacia-Knowledge-Base`.
7. In that repository open **Settings → Secrets and variables → Actions**:
   - Add repository variable `DKB_AUTOMATION_APP_ID` with the numeric **App ID** from the App's General page.
   - Add repository secret `DKB_AUTOMATION_APP_PRIVATE_KEY` with the complete contents of the downloaded PEM file. Never paste the private key into chat, a commit, an issue or a workflow log.

No installation ID, PAT, OAuth client secret, webhook or extra repository setting is required. Do not change branch protection or the repository's default workflow-token permissions. The workflows mint one-hour installation tokens restricted to this repository and request only the permissions needed by that specific write-back job. Until both the variable and secret exist, the workflows keep their current `GITHUB_TOKEN` fallback.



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
