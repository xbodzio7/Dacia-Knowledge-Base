# Session Failure Prevention and Evidence Discipline

**Status:** mandatory operational safeguards  
**Introduced:** 2026-11-30  
**Scope:** every AI continuation, GitHub operation, generated report, release review and user-interface audit.

This document converts recurring session-level failure modes into checks that must be performed before making claims or publishing changes. It supplements (and does not replace) `START_HERE.md`, `SESSION_CONTINUITY.md`, `AUTONOMOUS_MAINTAINER.md`, `QUALITY_AND_SOURCE_VALIDATION_PROTOCOL.md` and `GENERATED_ARTIFACT_FRESHNESS_GUARDRAILS.md`. Apply `project/RELIABILITY_AND_THROUGHPUT_GUARDS.md` as the implementation register for evidence-ledger, import, artifact, no-repeat, file-mode and throughput controls.

## 1. Evidence before status claims

1. Read the current default-branch SHA from GitHub before using a checkpoint. A SHA copied from a prior chat or older checkpoint is only a search hint, never proof of current state.
2. For every PR, record its current state, base SHA, head SHA, mergeability and merged status. A PR number alone does not identify the tested candidate.
3. Required CI results count only when they belong to the exact current PR head SHA. Any new commit, rebase, branch update or base movement invalidates prior exact-head evidence until checks are re-read.
4. Distinguish `success`, `failure`, `cancelled`, `skipped`, `pending` and missing checks. A skipped publish/deploy job is not a published release. A successful build or candidate artifact is not proof of a public tag, release or downloadable asset.
5. After a merge, verify `merged=true`, the merge commit, the changed paths and that the default branch points to or contains the merge commit. Then refresh the durable checkpoint.
6. If a connector response is truncated, skipped or ambiguous, do not interpret omitted data as an empty result. Repeat a narrower read and confirm the exact field needed.

## 2. Merge authorization and governance consistency

1. Green CI is a technical prerequisite, not sufficient authorization by itself. Never infer merge consent from a generic autonomy list, a previous merge, PR readiness or a generic request to continue. Honor the Project Owner's dated standing authorization recorded in `AUTONOMOUS_MAINTAINER.md` (2026-12-07) only when every specified readiness gate is freshly verified.
2. The standing owner instruction authorizes automatic squash-merge without per-PR confirmation only when the PR is open, non-draft, based on current `main`, zero commits behind, `mergeable=true`, `mergeable_state=clean`, and all six required checks pass on the exact head SHA. If that standing authorization is absent or does not apply, obtain explicit owner instruction. Preserve all six checks, target freshness and conflict gates; never bypass them or change branch protection.
3. Treat the latest explicit Project Owner instruction as operationally controlling when older repository text conflicts, but record and reconcile any stale narrative documentation.
4. **Resolved on 2026-11-30 by PR #959** (squash commit `1863a28f5b3b8c17acc995a15cb6dae899e4822b`): `merge_green_pull_request` was removed from canonical `project/state.json`; `tools/project_state.py` now rejects that operation and generates wording requiring explicit Project Owner approval; regression assertions were added to the existing contract test; and `project/STATE_SUMMARY.md` was regenerated through the canonical Baseline Repair workflow.
5. GitHub confirmed PR #959 merged, and `main` now points to the merge commit. The six required checks passed on the exact final PR head before merge. No branch-protection setting or required-check name was changed.
6. **Current owner authorization — 2026-12-07, PR #1011:** the Project Owner granted standing authorization for automatic squash-merging when the full readiness gate in `AUTONOMOUS_MAINTAINER.md` passes. This supersedes the per-PR approval requirement described in the historical PR #959 resolution above; it does not weaken any technical or security gate.
6. If this safeguard is discussed in older checkpoint/history text, treat those statements as historical snapshots superseded by PR #959. Do not reopen the resolved state/generator/test repair unless new repository evidence demonstrates a regression.

## 3. Checkpoint freshness and continuation

1. A continuation checkpoint must identify the exact current `main` SHA, latest merged PR/commit, active PRs with base/head SHAs, six required-check status, canonical current/next package, blockers, execution restrictions and next action.
2. Update the checkpoint in the same documentation-maintenance package that records a merge or other material repository transition, or immediately in a dedicated follow-up PR. A checkpoint that names an already merged PR as open, points to an old main SHA, or prescribes an already completed action is stale.
3. On `kontynuuj`, compare only changes since the last valid checkpoint; do not repeat completed analysis. If the checkpoint is stale, repair its facts from GitHub before continuing. Never copy a stale checkpoint forward.
4. Clearly label work as proposed, inspected, committed, PR-open, CI-validated, merged, published or blocked. A plan or conversation statement is not a persisted project change.

## 4. Generated reports and CI failure diagnosis

1. For a generated JSON/Markdown report family, use the canonical generator to regenerate the complete pair. Review both outputs together, including scope, counts, source references, metadata and semantic parity.
2. Never patch a generated report manually, refresh fingerprints blindly, weaken a `--check` gate, or skip a failing check merely to obtain a green workflow.
3. Classify failures before repair: source/product defect, stale generated output, generator defect, report-registry/dependency defect, test-contract defect, fixture contamination, environment/toolchain failure, external-service failure or permission/approval blocker.
4. Tests should assert stable semantic contracts and meaningful output invariants. Exact editorial wording should be asserted only when the wording itself is a declared interface or legal/source quotation contract. A wording-only mismatch still requires canonical regeneration and a complete diff review; it must not be hidden by weakening the freshness check.
5. Run focused generator/tests first, then the full required CI suite on the final exact PR head. Any commit after validation requires fresh checks.
6. Known example at introduction: PR #939 adds legacy catalogue price-history freshness checks. Its Duster `--check` failure is a real JSON/generator mismatch in `scope.limitations`, not an environment failure. Keep the PR blocked until the paired outputs are regenerated canonically, the complete diff is reviewed, the PR is updated to current main, and all six required checks pass on the final head.

## 5. Capability and tool-boundary discipline

1. Before a task, inventory the capabilities actually available in this session. Do not claim browser inspection, local execution, PDF rendering, artifact byte comparison, file creation or workflow dispatch unless the relevant operation actually succeeded and its result was inspected.
2. If a capability is unavailable or explicitly restricted, stop only the affected operation, record the exact blocker and continue with independent work that does not require that capability.
3. **Tool restrictions are operation-specific, not task-wide.** Do not bypass an explicit denial, missing permission, security control or user decision. However, the unavailability or rejection of one executor does not prohibit a different, independently permitted method. Identify the exact restricted operation, then evaluate available alternatives (including GitHub-native edits, approved remote workflows, connected applications or another authorized runtime). Use an alternative when its own permissions and policies allow it, it preserves auditability and provenance, and it does not weaken CI, branch protection, review, source validation or owner-approval gates. Do not use a different tool to impersonate an unavailable permission or to defeat the purpose of an explicit denial. If no compliant alternative exists, continue all independent work and record only the affected operation as blocked.
4. Distinguish source-level/static inspection from runtime behavior and visual verification. Report which layer was actually checked.
5. Do not treat an artifact's existence, filename or workflow success as proof of its contents. Inspect the artifact or an authoritative manifest/checksum when the task requires content verification.

## 6. User-interface audit completeness

1. Audit the final user-facing entry point, not just a base HTML template or one module. Trace the CLI/entry-point composition, injected markup, scripts, styles, data catalog and initialization order.
2. Identify which features are generated by composing separate modules. Check whether a feature is actually wired into the final page before recommending it as missing.
3. Separate confirmed implementation, automated regression coverage, runtime behavior and visual usability. Passing tests do not prove that controls are discoverable or visually usable; static source inspection does not prove browser behavior.
4. Before proposing a duplicate feature, search the final entry point, module exports, tests and consumer guide. Correct earlier assessments explicitly when deeper inspection changes the conclusion.
5. Prefer small usability improvements that expose existing data safely. Do not add rankings, inferred facts or apparent certainty where source coverage is incomplete.

## 7. Source and data integrity

1. A report, inventory or previous extraction is a navigation aid, not source evidence. Reconcile candidates against the current master data and authoritative source pages before import.
2. Preserve unresolved conflicts and ambiguous semantics as unresolved. Do not resolve them through inference, configurator tab presence, stale reports or convenience.
3. Before any import, check exact source identity, configuration applicability, duplicate keys, existing observations and downstream report impact. A verified no-op is preferable to a duplicate row.
4. When visual/source-page verification or current-master inspection is unavailable, stop the import-dependent step and continue only with safe documentation or code review.

## 8. Required closeout record

Every repair or preventive package should record:

- the observed failure mode and exact evidence;
- the root cause or the remaining uncertainty;
- the preventive control added;
- the regression test or CI gate that enforces it;
- exact PR head SHA and all six required-check conclusions;
- merge commit and post-merge default-branch SHA, if merged;
- any still-blocked operation and why it remains blocked.

A safeguard is not complete merely because it was described in chat. It is complete only when its repository implementation, tests/CI enforcement and durable checkpoint are verified.

## 9. Cross-document consistency preflight

Before starting a governed package, changing repository policy, or declaring a milestone ready, perform a scope-limited consistency pass across the documents that govern that work. This is a review gate, not a reason to repeat the full repository audit.

1. Read canonical `project/state.json` and identify the current/next package, autonomy policy, execution restrictions and required checks. Treat generated summaries and session notes as explanatory snapshots, never as competing canonical state.
2. Compare the applicable instructions in `START_HERE.md`, `AUTONOMOUS_MAINTAINER.md`, `AI_WORKING_AGREEMENT.md`, `WORKFLOW_PROFILES.md`, this file and the relevant domain standard. Include any document named by the active package.
3. Search for direct contradictions in operational verbs and permissions, especially: merge/approval, branch protection, check bypass, source priority, import authorization, generated-file editing, execution tools and claims of completion. A newer explicit owner instruction governs immediate action, but the stale repository instruction must be corrected in the same bounded documentation package.
4. Check generated documents by their declared generator/managed-block contract. Never resolve a generated-summary mismatch by hand-editing generated output; repair its source and use the canonical workflow.
5. Record each conflict as `found → authoritative rule → corrected location → validation`. If no conflict is found, record the documents and scope checked; do not claim a repository-wide audit.
6. Re-run this pass after changing a governing rule and inspect the complete diff for every changed document. A correction in one file does not establish that parallel instructions are consistent.
7. Do not modify branch protection, required-check names or security settings as part of this consistency repair. Escalate a genuinely new policy decision to the Project Owner.

A documentation safeguard is complete only when the changed instructions agree, generated content is refreshed through its canonical path where applicable, the resulting PR is checked on its exact final head, and the checkpoint records any remaining limitation.


## 10. Historical snapshot versus stale generated output

1. A report's older `as_of` date or smaller denominator does not, by itself, prove that it is stale. Before classifying it, inspect its generator, declared purpose, source boundary, registry status and tests.
2. Distinguish at least: current live report, intentionally frozen historical snapshot, reviewed decision/specification, and disposable export. Record the classification and exact as-of/source boundary.
3. Tests that explicitly preserve a historical snapshot are part of its contract. Do not remove fixed historical counts, regenerate its files from current master data, or register it as a current report merely to make totals agree.
4. Current release products must state their own snapshot date and denominator. Do not conflate dynamic current shortlists/comparison bundles with separately packaged historical portfolio reports.
5. If an archive includes both current and historical products, its navigation and release notes must label the historical products with their as-of date and explain that their counts are not current catalogue totals.
6. Only a report declared current/live should be refreshed through the report-freshness workflow. Historical artifacts remain immutable unless a separately scoped decision explicitly replaces or versions them.


## PDF OCR quality and control-character safeguards — 2026-12-02

A successful OCR process exit and complete page manifest prove execution coverage, not transcription accuracy. For real-PDF validation, check all three artifacts per page (native extracted text, OCR text, rendered PNG), and visually review dense tables, equipment markers, numeric specifications, dimensions and footnotes. OCR must remain candidate/search text and must never be the sole basis for master-data imports. Character-count ratios or text similarity are triage signals only; they cannot establish correctness of table alignment or symbols.

The current control-character detector compares characters against the literal string `"\\n\\r\\t\\f"` rather than actual newline, carriage-return, tab and form-feed characters. This incorrectly counts normal line breaks as suspicious controls. Fix the exclusion to use actual control characters, then report genuine unexpected C0 code points and per-page counts separately (the real-PDF sample contains U+0007 in pages 13–15). Preserve raw extracted/OCR text and stderr; never silently strip controls. Keep empty OCR outputs explicitly recorded (for example a cover page), and retain per-page OCR stderr even when the process exit status is successful. A complete run can therefore be pipeline-PASS while semantic OCR quality remains unverified or fails review.


## 11. Source-bounded availability import safeguards

Dedicated availability importers must enforce the same provenance and no-overwrite guarantees as scalar/range importers, while respecting the separate availability schema.

1. Bind each importer to one exact source code, archived file path and SHA-256, observation date, printed page scope and explicit configuration set. Verify the archived bytes and registered source identity before planning or writing.
2. Validate every configuration against active master records and the exact source-to-configuration relationship set. Do not expand grade-level matrix cells to powertrains, transmissions or configurations outside those registered links.
3. Validate active attribute definitions, compatible data types and active availability-status vocabulary. Treat `standard`, `optional`, `not_available`, `unknown` and `package` as distinct states; never collapse option/package markers into standard equipment.
4. Require exact row-level marker mappings and source-page notes. Keep internal source contradictions, composite representations and unproven applicability in explicit non-import/deferred records.
5. Before writing, check the full natural key (`configuration_code`, `attribute_code`, `observation_date`, `source_code`), observation code and ID for duplicates or conflicts. Refuse partial/conflicting prior imports and any unexpected master-ID suffix; never overwrite a later source-dated observation.
6. Provide a read-only planning mode and a strict post-import check. Apply only the validated missing suffix, write to a temporary file and atomically replace the master; rerun the strict check after the write.
7. Test the importer through the existing shared unittest contract where possible, including source identity, exact configuration scope, marker mapping, duplicate prevention, no-write planning and canonical-master immutability. Do not add a one-off test module that the repository's unittest discovery does not execute.
8. A passing importer contract test proves the implementation contract only. It does not prove that the real `--apply` operation has run. Record planned, applied and independently checked states separately; keep `project/state.json` unchanged until the master import and downstream reconciliation are complete.

These safeguards are intended to prevent source/date conflation, grade-scope leakage, silent duplicate rows, historical overwrite and claims of application based only on CI.


## 12. Deleted-test handling in CI contract scanners

Repository test-contract scanners that inspect changed paths from `git diff --name-only` must distinguish added/modified files from deleted files.

1. Before parsing a changed path, confirm that it exists in the candidate working tree. A deleted test module is not a malformed Python test and must not be passed to an AST parser.
2. Keep deletion visible in the reviewed diff; skipping the absent file from source parsing must not hide the deletion itself from PR review.
3. Add a scanner self-test for a deleted/nonexistent test path so the guard cannot regress to treating a legitimate removal as a parser failure.
4. Do not weaken the scanner's checks for test modules that still exist. Continue applying the full shared-master assertions to every existing changed test file.

This safeguard was added after PR #983 removed a top-level test function that the canonical `unittest discover` command did not execute. The shared-master guard initially failed while trying to parse that now-deleted path; the correction filters nonexistent paths and covers the behavior in its self-test.


## 13. Validate importer field names against canonical CSV headers

Before implementing an importer or data validator, inspect the actual canonical CSV header and representative exact rows from the target branch. Do not infer field names from natural-language concepts or another table's schema.

- Use the exact declared field names (for example, configuration records use `powertrain_label` and `transmission_type`, not `powertrain` and `gearbox`).
- Add a contract test that exercises the real master fixture through the importer validation path, not only a mocked or hand-built record.
- When CI reports a missing/incompatible entity, inspect the failing line and canonical header before changing source data or weakening validation.
- Preserve exact semantic checks and fix the schema mapping; never bypass the validation to make CI green.

This was added after the page-19 availability importer correctly rejected its own test fixture because two guessed configuration field names did not exist in the canonical master schema.


## 14. Test workflow security invariants, not incidental source spelling

A workflow contract test must verify the security property implemented by the workflow, not assume a particular positive/negative comparison spelling.

1. For fail-closed guards, assert the rejection condition and the protected values it compares. For example, a guard that throws when `mainRef.object.sha !== base` is the correct inverse form of a requirement that the current main SHA equals the expected base; do not assert that the source must literally contain `mainRef.object.sha === base`.
2. Where practical, extract a small pure validation helper and test its behavior with matching and mismatching inputs. If a static workflow contract is necessary, assert all relevant identity dimensions (PR open state, base branch, base SHA, head SHA, repository identity and branch) without overfitting whitespace or equivalent syntax.
3. Keep the workflow's actual fail-closed semantics authoritative. Never weaken a runtime guard merely to satisfy a brittle string assertion.
4. When a contract test fails, inspect the exact workflow text and test assertion before editing either. Record whether the defect is in runtime behavior, the test contract or both.
5. Re-run the affected test suite and all six required checks on the new exact PR head. A previous PASS or failure cannot be carried forward to a changed head.

This safeguard was added after PR #985's first Quality run failed across Python 3.10, 3.13, 3.14 and Windows because the test expected the literal positive comparison `mainRef.object.sha === base`, while the workflow correctly used the fail-fast condition `mainRef.object.sha !== base`. The runtime workflow guard was not defective; the contract assertion was overfitted to source spelling.


## 15. Mandatory three-stage closure for every newly discovered failure

Every material failure discovered during repository work must be closed through all three stages before the affected package is declared complete:

1. **Repair the observed failure.** Preserve the failing exact SHA, workflow/run/job/step, error excerpt and affected input. Correct the actual defect; do not hide it by weakening a valid check, deleting useful coverage or reclassifying a failure as a skip.
2. **Identify and close the prevention gap.** Explain why the existing test, validator, workflow or documentation did not catch the issue earlier. Add the smallest effective preventive control in the correct layer: input validation, regression test, workflow guard, source/schema contract or maintained instruction.
3. **Prove the control and preserve the evidence.** Add or extend a test that would fail if the defect returned. Run the relevant validation through an authorized execution path, then require all six standard checks on the final exact PR head. Record the correction, control, test, exact head and check conclusions in the failure-prevention log and session continuity.

Use explicit lifecycle labels: `observed`, `diagnosed`, `fixed`, `guard_added`, `validated`, and `closed`. A failure is not `closed` merely because its code fix was committed; the preventive control and evidence must also be present. If execution or CI is pending/blocked, retain the accurate intermediate status and continue independent work. Never change branch protection or bypass a required check to close a failure.


## 16. Untrusted analysis artifacts must never authorize privileged write-back

A checksum manifest generated by the same job that executes PR-controlled code proves that the transferred bytes were not accidentally changed after manifest creation. It does not authenticate the artifact's semantic contents or establish that the producer followed the intended importer, source, schema or no-overwrite rules.

1. Keep workflows that execute PR-controlled code read-only and do not persist checkout credentials or expose write tokens/secrets to that job.
2. Treat every artifact produced by that job as untrusted data, even when its checksum validates and its paths match an allowlist.
3. Do not feed such an artifact into a privileged job that commits or pushes it based only on checksum, PR identity, base/head SHA and path checks. Those checks protect identity and transport, not semantic integrity.
4. The default safe design is plan-only: upload the artifact for human review and provide no automated write-back, commit, push or dispatch path.
5. If a future write-back is required, trusted code from the protected default branch must independently reconstruct or validate the exact proposed semantic delta against registered source bytes/hash, canonical schema, candidate IDs, configuration applicability, natural keys, append-only/no-overwrite constraints and the exact permitted output set. The artifact must be parsed as data only; never execute its contents.
6. Add regression tests that assert the absence of privileged write permissions and write-back actions in the plan-only workflow. If a trusted validator is later introduced, test both accepted and adversarial semantic deltas, not only manifest/checksum validity.

This safeguard was added after static review of the Stepway runner showed that its staging job executed PR-controlled importer code and generated both an artifact and its checksum manifest, while a separate write-enabled job trusted that manifest plus a path allowlist before committing the files. Separation of jobs and credentials reduced direct code-execution exposure but did not independently establish the artifact's semantic integrity. The runner is therefore restricted to plan-only review until a trusted semantic-validation boundary exists.


## 15. Source-edition-aware technical completeness slots

A technical completeness slot may be supported by more than one source edition while remaining one semantic slot in the per-configuration denominator. Do not treat repeated `(attribute_code, fuel_type_code)` pairs as duplicates without first considering source identity and effective dates.

1. A slot definition may carry `source_code` and `effective_from`. Its source must be active and registered for at least one configuration in the report scope.
2. A source-scoped slot applies only to configurations whose registered source links include that source. An unscoped slot applies to the complete declared configuration set.
3. Multiple valid source-edition definitions of the same semantic attribute/fuel slot count once for each configuration to which the slot applies; they must not inflate the denominator.
4. Observations outside the source-scoped slot set must fail closed. Do not resolve a collision by deleting a source observation, overwriting historical data, or weakening duplicate checks.
5. Regression tests must cover multiple source editions for one semantic slot, effective-date cutoffs, configuration/source-link isolation, unlinked or inactive source rejection, and stable denominator/report counts.
6. Keep the report's source-level provenance and historical observations intact. The completeness denominator describes applicable semantic slots, not the number of source editions documenting them.

This safeguard was added after the 2026-12-08 Stepway brochure reconciliation exposed a false duplicate in the current completeness generator when February brochure and later configurator evidence documented the same technical slot.


## 17. Source-edition slot parity, historical boundaries and idempotency

Technical-slot definitions are versioned evidence declarations, not independent semantic denominator entries. Every consumer of a completeness scope must apply the same contract:

1. Identify a semantic technical slot by `(attribute_code, fuel_type_code)` for the exact configuration.
2. Apply the `as_of` cutoff to `effective_from` before counting or reporting the slot.
3. Apply a non-empty `source_code` only to configurations whose source registry links that exact source edition.
4. Collapse multiple applicable definitions of the same semantic slot for one configuration to one denominator entry. Separate source editions or effective-date definitions must not inflate counts.
5. Reject an exact duplicate definition, invalid date, inactive source or source that is not linked to any scoped configuration. Do not silently drop malformed definitions.
6. Keep historical and current scopes separate. A future definition is excluded before its effective date; an undated definition in a historical scope follows the existing fail-closed completeness contract.

The configuration-completeness and source-coverage generators must be tested against the same source/configuration fixture. Their technical applicable/expected denominators must agree after matching source links and `as_of`; differences in present/missing totals are valid only when their record-state definitions explicitly explain them. Test source-edition overlap, multiple effective dates for one semantic slot, future cutoffs, unlinked sources, and duplicate-definition rejection.

Every deterministic report test should call the collector more than once and compare the complete serialized output. Where a generator writes files, separately verify no-op regeneration and that only its declared output allowlist changes. These tests complement—not replace—the report registry, fingerprint/freshness checks and six exact-head required checks.

The source-coverage summary field `technical_slots_per_configuration` counts unique semantic slot pairs after the `as_of` cutoff, not raw source/effective-date definitions. Per-configuration calculations still apply each configuration's exact source link before counting.


## 18. Mandatory no-repeat and cross-session work continuity gate

The project must not spend time or compute repeating work whose valid results already exist. This is a hard operating rule, not a preference.

### 18.1 Required preflight before every task or package

Before source extraction, page review, OCR, report generation, data import, reconciliation, test implementation or CI dispatch:

1. Read canonical `project/state.json` and the current package selector. Then read the relevant current operating docs, package plan/change-impact matrix, report registry and source registry.
2. Review the most recent relevant ChatGPT project conversations/session summaries using the available conversation-history retrieval capability. Extract only concrete prior decisions, completed steps, artifact identifiers, failed attempts, unresolved issues and user constraints. Conversation history is a navigation/checkpoint source, not a substitute for repository evidence.
3. Reconcile the conversation findings against the live GitHub repository: current `main` SHA, active PR heads/diffs, recent commits, workflow runs/jobs/logs, artifacts, report fingerprints, source hashes and current master rows. GitHub/repository state wins whenever history and repository disagree.
4. Build a scoped reuse map: task/page/candidate → existing source artifact and SHA → extraction/OCR/render outputs → review/disposition → import spec → master rows → reports/tests/CI. Mark each unit `complete_reuse`, `needs_refresh`, `new_work` or `blocked`.
5. Check natural keys, observation IDs, source/date scope and exact configuration applicability against current master data before planning any import. Existing IDs/specs are not assumed unused or valid merely because they are present in a package directory.
6. Do not repeat an operation marked `complete_reuse`. Re-run only when an explicit freshness rule fails, inputs changed, an output is missing/corrupt, a test/regression requires it, or the user explicitly requests a new independent verification. Record the concrete reason and narrowest required scope before rerunning.
7. Do not re-extract or re-render source pages when a matching source SHA, page artifact and extraction/OCR manifest already exist and pass their completeness/freshness checks. Reuse those outputs and visually inspect only pages/crops whose evidence is missing, stale, ambiguous or specifically requires human visual confirmation.
8. Do not regenerate a report that is already current for the exact input fingerprints. Use its recorded status and dependency graph. Regenerate only affected live reports after a real upstream change.
9. Do not create a new PR, branch, issue, ledger, report or workflow run if an existing one already covers the same package and exact input/output scope. Extend or repair the existing work item where safe.
10. A failed workflow is an attempted operation, not a completed result. Inspect the exact failing step/log, preserve successful prior steps, repair the cause, and retry only the failed or invalidated scope.

### 18.2 Durable work/evidence ledger

For each material package, preserve a machine-readable or structured checkpoint containing:
- stable package/task ID and scope;
- source code/revision, file path, source SHA-256 and relevant page/line anchors;
- existing extraction, OCR, render and review artifact IDs/paths plus hashes/manifests;
- candidate IDs and dispositions;
- import-spec paths, proposed IDs/natural keys, applied IDs and resulting master commit/blob fingerprints;
- report IDs, input fingerprints, freshness state and regeneration reason;
- workflow run IDs, exact head/base SHA, job conclusions and artifact IDs;
- completed/no-op/excluded/blocked items, with reasons;
- exact next action and what must not be repeated.

Update the checkpoint in the same PR that changes package state, or in a focused continuity PR immediately afterward. A checkpoint must describe verified repository facts, not intentions as completed work. Preserve previous checkpoint history rather than silently rewriting past outcomes.

### 18.3 Conversation history is mandatory supplemental context

At each `kontynuuj`, inspect recent relevant project conversations in addition to the repository checkpoint. Search specifically for the last user-approved task, the last assistant-confirmed completed work, exact artifact/run/PR IDs, failures, and explicit constraints. Compare those findings with GitHub before proceeding. Never ask the user to repeat information already present in either source. If conversation retrieval is unavailable, state that limitation and continue only from repository evidence; do not pretend that conversation history was checked.

### 18.4 Retry and runner idempotency

Every runner/importer must preflight the exact current master state before doing work. It must:
- detect already-applied natural keys and exact IDs and return a clear verified no-op when the intended state is already present;
- fail closed on partial application, stale/occupied IDs, ID-sequence drift, conflicting values or unexpected master suffixes;
- report the first conflicting key/ID and exact remediation rather than rerunning the whole package;
- separate expensive extraction/review from cheap validation/import planning;
- support safe retry of only failed or invalidated stages, never blindly restart all prior successful work.

No runner may interpret an old prepared import specification as authority to append its old numeric IDs. Reconcile it against the current master allocator and regenerate/renumber only through the canonical importer/spec generator, preserving stable natural keys and provenance.

### 18.5 Compliance

A package may not be marked started until the preflight identifies the existing work and reuse map. A package may not be marked complete until new outputs are verified and the checkpoint is updated. Any repeated work must have a recorded freshness, integrity, regression or user-request reason.


## 19. Mandatory state and documentation close-out (transactional)

This section is a hard completion gate for **every** material project action: a package start/completion, source review, import/apply, report regeneration, code/workflow/documentation change, PR ready/merge/close event, CI repair, failed runner or any event that changes the verified next action. The Project Owner must never need to remind the assistant to update project state or continuity documentation.

### 19.1 Close-out sequence — execute before reporting completion

1. **Capture verified facts:** re-read live `main`, exact branch/PR state, commit SHA, merge SHA/time, current-base relationship, exact-head required checks and relevant run/job/artifact IDs. Do not rely on conversation statements or stale checkpoints.
2. **Update canonical state only when warranted:** update `project/state.json` through the canonical state-transition tooling when package lifecycle, baseline counters, current/next package or autonomy policy actually changes. Do not mutate it merely to record a documentation-only PR merge. Preserve its schema and transition gates.
3. **Regenerate derived state:** regenerate `project/STATE_SUMMARY.md` using the canonical generator/workflow whenever `state.json` changes or a required baseline repair applies. Never hand-edit generated output. Verify the generated file against its source.
4. **Append the continuity checkpoint:** add a newest dated entry to `project/SESSION_CONTINUITY.md` for every material transition, including exact facts, what changed, what did not change, checks, completed/no-op/excluded/blocked items, and one next action. Explicitly supersede stale operational instructions without deleting historical audit records.
5. **Synchronize session notes:** update `project/SESSION_STATE.md` and any affected operational docs in the same PR or immediately after merge. Search the affected documents for stale PR status, branch/SHA, package pointer, blockers, permissions, workflow capability and autonomy statements. Keep historical facts but label them historical/superseded.
6. **Run close-out validation:** execute `python tools/dkb.py project-state --check` and `python tools/dkb.py documentation-baseline --check` on the final candidate tree, plus the required tests/CI. After merge, re-read `main` and the canonical files to verify that the merged result is actually present. A pre-merge green check does not prove post-merge documentation synchronization.
7. **Only then report closure:** state exact commit/PR, checks and current next action. Distinguish recorded counters from newly executed tests. Do not call a task fully complete if any close-out step remains outstanding.

### 19.2 Atomicity and blocked capability handling

- Prefer updating the package/continuity checkpoint in the same PR that changes package state. For a merge event or follow-up fact not knowable before merge, create a focused continuity update immediately afterward; keep it in the active work queue until merged and verified.
- If canonical generation, repository write, or validation is unavailable, mark the close-out `ACTION_REQUIRED`, name the exact unavailable operation and resume point, and do not claim completion. Continue independent safe work only if it cannot make the state more ambiguous.
- Never silently skip a documentation write because the primary code/data task is finished. Never hand-edit generated `STATE_SUMMARY.md` or claim a generated baseline is current without generator/check evidence.
- A stale narrative checkpoint is a correctness defect even when all CI checks are green. The newest verified checkpoint supersedes older operational directions; historical entries remain for audit only.
- If `state.json` is unchanged, explicitly record why (for example, governance-only PR with no package lifecycle or master-data change). Do not manufacture a package transition to make the counters appear current.

### 19.3 Automated enforcement

The existing startup/continuity contract test must assert the presence of this close-out section and its required terms: canonical `state.json`, generated `STATE_SUMMARY.md`, `SESSION_CONTINUITY.md`, `SESSION_STATE.md`, exact-head evidence, post-merge verification, both canonical check commands, and the `ACTION_REQUIRED` blocked-capability rule. Keep the existing test method and count baseline; do not add a test method solely for these string-contract assertions.

### 19.4 Compliance

No task is considered fully closed until the close-out sequence is complete or the remaining step is explicitly recorded as `ACTION_REQUIRED` with a durable resume point. The assistant—not the Project Owner—is responsible for maintaining the current checkpoint and surfacing genuine access/permission blockers proactively.
