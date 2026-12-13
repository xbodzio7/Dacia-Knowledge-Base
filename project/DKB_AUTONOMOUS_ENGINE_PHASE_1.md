# DKB Autonomous Engine — Phase 1: GitHub Automation

**Status:** merged to main; schedule registration refresh and off-peak adjustment proposed; first scheduled production observation pending  
**Scope:** safely dispatch missing required validation workflows for eligible pull requests  
**Execution:** trusted GitHub Actions workflow on `main`; no local checkout or separate server required

## Audit findings

The repository already has substantial automation that must be reused:

- `.github/workflows/quality.yml` and `.github/workflows/repository-baselines.yml` expose `workflow_dispatch` and validate an explicitly selected branch.
- `.github/workflows/baseline-repair.yml` and `.github/workflows/verified-stepway-artifact-writeback.yml` demonstrate trusted-main dispatch patterns and strict separation between read-only PR code and privileged jobs.
- `project/state.json` is the canonical source for the six required PR checks and the standing exact-head merge policy.
- The connected ChatGPT GitHub integration can inspect runs and edit repository content, but does not expose a workflow-dispatch operation.
- The GitHub Actions token can be granted narrowly scoped `actions: write` within a trusted workflow. No personal access token or password is stored in the repository or chat.

## Phase 1 implementation

The `dkb-autonomous-engine.yml` workflow is configured for six runs per hour, ten minutes apart, and can also be started manually from `main`. It:

1. Reads open pull requests targeting `main`.
2. Considers only non-draft PRs whose head branch belongs to this same repository.
3. Uses an explicit allowlist containing only `quality.yml` and `repository-baselines.yml`.
4. Looks up workflow runs for the exact PR branch and head SHA.
5. Dispatches a workflow only when no run exists for that exact SHA.
6. Does not blindly retry failed runs; a failed result remains visible for diagnosis rather than creating a retry loop.
7. Writes a run summary containing the trigger, scheduled cron expression when applicable, ref, commit SHA, run link and number of open PRs scanned.

The engine runs trusted code from `main`. PR code is executed only by the existing unprivileged validation workflows, which retain read-only permissions and `persist-credentials: false`.

## Schedule reliability investigation

- The workflow is confirmed `active`, the repository default branch is `main`, and the schedule definition is present on `main`.
- The current schedule expression previously used `*/10 * * * *`; no `schedule` event run was found for the verified main SHA after deployment. This does not prove whether GitHub failed to register the trigger or delayed/dropped the scheduled event.
- GitHub documents that scheduled events are best-effort, may be delayed during high load, and can be dropped; the start of each hour is specifically identified as a high-load period. Scheduled workflows run only from the default branch. GitHub also notes that a schedule can stop when its associated actor account is suspended, deleted or deprovisioned.
- The proposed change moves the six ten-minute slots to `7,17,27,37,47,57 * * * *`, away from minute zero. Changing the cron line also refreshes the schedule registration and associates future scheduled runs with the actor who makes that change.
- The updated run summary records trigger and schedule metadata so a later run can be distinguished from push or manual execution without relying only on the Actions UI.

Official operational references:
- [GitHub: Troubleshooting workflow triggers](https://docs.github.com/en/actions/how-tos/troubleshoot-workflows)
- [GitHub: Events that trigger workflows — schedule](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule)

Do not describe the schedule as operational until at least one actual `event=schedule` run is observed on `main`. A `workflow_dispatch` run is useful to test the workflow body but does not prove the cron trigger works.

## Explicitly out of scope for Phase 1

- No automatic merge. The assistant continues to apply the existing six-check, exact-head, current-base, zero-behind, clean-mergeability and package-specific gates before using the standing squash-merge authorization.
- No branch updates, force pushes, source imports, artifact write-back or branch-protection changes.
- No automatic retry of failed checks.
- No external credentials, personal access token or new GitHub App installation.
- No browser automation against arbitrary third-party websites.

## Safety contract

- Workflow dispatch allowlist is fixed to the two required validation workflows.
- Only same-repository, open, non-draft PRs targeting `main` are eligible.
- The engine itself executes only from `refs/heads/main`.
- Dispatch is bound to the exact current PR branch; an existing run is matched by its exact `head_sha`.
- The workflow has `actions: write`, `contents: read`, and `pull-requests: read`; it has no repository content write or PR write permission.
- It never uses `pull_request_target` or `workflow_run`.
- A static safety-contract checker runs before dispatch and asserts the off-peak schedule and invocation telemetry.
- Existing six required checks, branch protection and merge rules remain unchanged.

## Acceptance criteria

1. **PASS:** the original workflow safety-contract checker passed on all three supported Python versions before Phase 1 merge.
2. **PASS:** all six required checks passed on exact Phase 1 PR head `69dac01e45b24cd66b1f54ac761fee9a9d44131b` before merge.
3. **PASS:** the in-workflow contract checker verified the exact workflow allowlist, exact-head matching, main-only execution and same-repository/non-draft/main-base eligibility guards.
4. **PENDING:** the updated off-peak schedule produces an actual `event=schedule` run on `main`.
5. **PENDING:** a production observation confirms an existing exact-head run is not dispatched again and an eligible PR with no run receives only the missing allowlisted workflow.
6. **PASS BY DESIGN REVIEW:** the controller has no repository content write, PR write, branch mutation or merge permission.

## Known limitation

This first increment automates the missing-dispatch problem. It does not yet diagnose or repair a failed check, nor does it merge a PR. Those capabilities require a separate phase with additional read/merge permissions and explicit tests for every gate. The controller deliberately fails closed rather than treating missing or ambiguous check data as success.

## Rollout

The controller is introduced through a normal PR. The schedule adjustment becomes active only after that PR is merged to `main`. Observe the next scheduled slots without further cron edits; repeated changes would reset the diagnostic window. If no scheduled run appears after a reasonable observation period, investigate the schedule actor/account and GitHub Actions scheduler state rather than repeatedly changing the workflow.


## Phase 2 hand-off

Phase 2 begins with a read-only state-aware task planner. See project/DKB_AUTONOMOUS_ENGINE_PHASE_2.md for its scope, explicit limitations, capability roadmap and acceptance boundary. The planner reports the canonical next package and its recorded action; it does not execute source work or claim TinyFish replacement.
