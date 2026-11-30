# Session Failure Prevention and Evidence Discipline

**Status:** mandatory operational safeguards  
**Introduced:** 2026-11-30  
**Scope:** every AI continuation, GitHub operation, generated report, release review and user-interface audit.

This document converts recurring session-level failure modes into checks that must be performed before making claims or publishing changes. It supplements (and does not replace) `START_HERE.md`, `SESSION_CONTINUITY.md`, `AUTONOMOUS_MAINTAINER.md`, `QUALITY_AND_SOURCE_VALIDATION_PROTOCOL.md` and `GENERATED_ARTIFACT_FRESHNESS_GUARDRAILS.md`.

## 1. Evidence before status claims

1. Read the current default-branch SHA from GitHub before using a checkpoint. A SHA copied from a prior chat or older checkpoint is only a search hint, never proof of current state.
2. For every PR, record its current state, base SHA, head SHA, mergeability and merged status. A PR number alone does not identify the tested candidate.
3. Required CI results count only when they belong to the exact current PR head SHA. Any new commit, rebase, branch update or base movement invalidates prior exact-head evidence until checks are re-read.
4. Distinguish `success`, `failure`, `cancelled`, `skipped`, `pending` and missing checks. A skipped publish/deploy job is not a published release. A successful build or candidate artifact is not proof of a public tag, release or downloadable asset.
5. After a merge, verify `merged=true`, the merge commit, the changed paths and that the default branch points to or contains the merge commit. Then refresh the durable checkpoint.
6. If a connector response is truncated, skipped or ambiguous, do not interpret omitted data as an empty result. Repeat a narrower read and confirm the exact field needed.

## 2. Merge authorization and governance consistency

1. Green CI is a technical prerequisite, not user authorization. Never infer merge consent from a standing autonomy list, previous merge, PR readiness, or a generic request to continue.
2. Require an explicit owner instruction applicable to the PR being merged. Preserve all six required checks, target freshness and conflict gates. Never bypass them or change branch protection as a shortcut.
3. Treat the latest explicit Project Owner instruction as operationally controlling when older repository text conflicts, but do not silently leave the canonical state inconsistent.
4. The following governance mismatch was confirmed on 2026-11-30 and remains an open repair until corrected in one validated package:
   - `project/state.json` still includes `merge_green_pull_request` in `autonomy.allowed_operations`;
   - `tools/project_state.py` still generates standing-authorization wording that includes green merges;
   - `project/STATE_SUMMARY.md` consequently repeats that wording;
   - `project/AUTONOMOUS_MAINTAINER.md` and the quality protocol already require explicit owner approval.
5. Repair this mismatch atomically: update canonical `state.json`, update the canonical summary generator, add a regression test that rejects automatic/standing merge authorization, regenerate `STATE_SUMMARY.md` with the canonical generator, and pass state/documentation checks. Never hand-edit the generated summary or change only one of these files.
6. Until the repair is merged, do not interpret `merge_green_pull_request` as effective authorization. Do not select or execute merge operations based on that obsolete state value.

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
3. Never use another executor, connector or route to evade an active restriction. Do not infer that a temporary tool limit has expired without positive evidence.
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
