# DKB Autonomous Engine — Phase 1: GitHub Automation

**Status:** merged to main; first scheduled production observation pending  
**Scope:** safely dispatch missing required validation workflows for eligible pull requests  
**Execution:** trusted GitHub Actions workflow on `main`; no local checkout or separate server required

## Audit findings

The repository already has substantial automation that must be reused:

- `.github/workflows/quality.yml` and `.github/workflows/repository-baselines.yml` expose `workflow_dispatch` and validate an explicitly selected branch.
- `.github/workflows/baseline-repair.yml` and `.github/workflows/verified-stepway-artifact-writeback.yml` demonstrate trusted-main dispatch patterns and strict separation between read-only PR code and privileged jobs.
- `project/state.json` is the canonical source for the six required PR checks and the standing exact-head merge policy.
- Existing project documentation explicitly records that the connected ChatGPT GitHub integration cannot dispatch Actions workflows. It can inspect runs and edit repository content, but it does not expose the dispatch operation.
- The GitHub Actions token can be granted narrowly scoped `actions: write` within a trusted workflow. This removes the need to place a personal access token or password in the repository or chat.

## Phase 1 implementation

The new `dkb-autonomous-engine.yml` workflow runs every ten minutes and can also be started manually from `main`. It:

1. Reads open pull requests targeting `main`.
2. Considers only non-draft PRs whose head branch belongs to this same repository.
3. Uses an explicit allowlist containing only `quality.yml` and `repository-baselines.yml`.
4. Looks up workflow runs for the exact PR branch and head SHA.
5. Dispatches a workflow only when no run exists for that exact SHA.
6. Does not blindly retry failed runs; a failed result remains visible for diagnosis rather than creating a retry loop.
7. Writes a concise run summary.

The engine runs trusted code from `main`. PR code is executed only by the existing unprivileged validation workflows, which retain read-only permissions and `persist-credentials: false`.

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
- A static safety-contract checker runs before dispatch.
- Existing six required checks, branch protection and merge rules remain unchanged.

## Acceptance criteria

1. **PASS:** the workflow safety-contract checker passed on all three supported Python versions.
2. **PASS:** all six required checks passed on exact PR head `69dac01e45b24cd66b1f54ac761fee9a9d44131b` before merge.
3. **PASS:** the in-workflow contract checker verified the exact workflow allowlist, exact-head matching, main-only execution and same-repository/non-draft/main-base eligibility guards.
4. **PENDING:** a production observation must confirm that an existing exact-head run is not dispatched again and an eligible PR with no run receives only the missing allowlisted workflow.
5. **PASS BY DESIGN REVIEW:** the controller has no repository content write, PR write, branch mutation or merge permission.

## Known limitation

This first increment automates the missing-dispatch problem. It does not yet diagnose or repair a failed check, nor does it merge a PR. Those capabilities require a separate phase with additional read/merge permissions and explicit tests for every gate. The controller deliberately fails closed rather than treating missing or ambiguous check data as success.

## Rollout

The controller is introduced through a normal PR. It becomes active only after that PR is reviewed by the existing CI and merged to `main`. Scheduled execution then requires no manual workflow input. The first production cycle should be observed before adding automatic retry or merge behavior.
