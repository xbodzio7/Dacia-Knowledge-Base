# DKB GitHub App automation

## Purpose

Use a short-lived GitHub App installation token for trusted automation that writes commits to PR branches, opens PRs, or dispatches downstream workflows. This avoids the special approval behavior associated with PR events created by the repository's `GITHUB_TOKEN`.

The shared composite action is `.github/actions/dkb-automation-token/action.yml`. It restricts installation tokens to `xbodzio7/Dacia-Knowledge-Base`. Until both repository secrets are configured, it deliberately falls back to `GITHUB_TOKEN` and emits a warning; the workflows remain operational, but PR-triggered workflow runs may still require owner approval.

## GitHub App configuration

Create a GitHub App under the repository owner account with these settings:

- **GitHub App name:** `DKB Autonomous Engine` (or another available unique name).
- **Homepage URL:** `https://github.com/xbodzio7/Dacia-Knowledge-Base`.
- **Webhook:** disable the webhook; the workflows use GitHub Actions and REST API events, not App webhooks.
- **Repository permissions:**
  - **Contents:** Read and write — create commits and update automation branches.
  - **Pull requests:** Read and write — inspect PR identity and open/update PRs.
  - **Actions:** Read and write — read run/artifact metadata and dispatch protected workflows.
  - **Metadata:** Read-only — GitHub requires this permission.
- Do not grant Administration, Checks, Issues, Workflows, or organization permissions. The current write paths do not require them.
- Install the App on **Only select repositories**, selecting only `Dacia-Knowledge-Base`.

Generate a private key from the App settings. Keep the PEM private key locally; never paste it into ChatGPT, an issue, a commit, or a workflow log.

## Repository secrets

In the DKB repository, open **Settings → Secrets and variables → Actions → New repository secret** and add:

1. `DKB_AUTOMATION_APP_ID` — the numeric App ID shown on the App's General settings page.
2. `DKB_AUTOMATION_APP_PRIVATE_KEY` — the complete PEM private-key contents, including the BEGIN/END lines.

Both are repository **secrets**. No installation ID is needed: `actions/create-github-app-token` resolves the installation from the owner and selected repository.

## Workflows using the App token

- `baseline-repair.yml` — commit to the verified PR branch and dispatch the two required checks.
- `dkb-ae-approved-import-writeback.yml` — push the verified package branch and open its PR.
- `dkb-ae-auto-writeback-dispatch.yml` — dispatch the independently validated protected publisher.
- `verified-stepway-artifact-writeback.yml` — update the verified PR branch and dispatch its required checks.
- `verified-pdf-candidate-coverage-refresh.yml` — write refreshed coverage reports to the same pushed branch. The checkout does not persist credentials; the App token is exposed only to the final trusted inline push step, never to branch-controlled analysis code.
- `dkb-autonomous-engine.yml` — use a separate `Pull requests: write` token only for the final exact-head guarded merge API call; reads and workflow dispatches retain `GITHUB_TOKEN`.

Read-only operations may continue to use `GITHUB_TOKEN`. The shared helper requests only Contents, Pull requests and Actions permissions and creates a short-lived token scoped to the one DKB repository.
The Stepway write-back keeps the PR-branch checkout credential-free (`persist-credentials: false`); the App token is supplied only to the trusted inline push and dispatch steps, never to Python/importer code from the PR branch.

The shared helper narrows the installation-token permissions per workflow:

| Workflow | Token permissions |
|---|---|
| Baseline Repair | Contents write, Pull requests read, Actions write |
| AE approved-import write-back | Contents write, Pull requests write |
| AE automatic write-back dispatch | Actions write |
| Verified Stepway write-back | Contents write, Pull requests read, Actions write |
| Verified PDF Candidate Coverage Refresh | Contents write (only final push step) |
| DKB Autonomous Engine guarded merge | Pull requests write (only final merge API call) |

Blank permissions are not requested from the installation token. The App itself must be granted the union of these repository permissions so each workflow can request only its own subset.

## Write paths deliberately not migrated

A repository-wide workflow inventory also found other write-capable workflows. They are intentionally outside this change because they do not create or update a pull-request branch:

- `source-assimilation-jogger-audit.yml`, `source-assimilation-spring-audit.yml` and `source-assimilation-bigster-audit.yml` archive verified source binaries to dedicated data branches.
- `publish-approved-data-product.yml` creates a verified immutable GitHub Release.

These remaining paths have separate purposes and do not create or synchronize a PR branch. They retain their existing permissions and safety contracts. Do not broaden the App migration to them without a separate demonstrated need.

For Coverage Refresh, the App credential is deliberately unavailable while the checked-out branch's Python reconciliation code runs. `actions/checkout` uses `persist-credentials: false`; only the final inline commit/push step receives the short-lived token through a one-command Git HTTP header. For the AE merge supervisor, the App token is created immediately before the final merge step and is not used for candidate discovery, PR/check reads, or dispatches. Both changes preserve the exact-head, current-base, six-required-check merge gate.

## Verification after configuration

After the secrets are added, trigger one safe write-back workflow on an approved test package/PR and confirm:

1. The log says it is using a short-lived repository-scoped GitHub App installation token (never print the token).
2. The resulting `pull_request` event workflow runs normally without an approval-required state.
3. The exact-head required checks pass and existing branch protection remains unchanged.
4. The token is revoked at job completion by the action.

Do not remove the fallback or weaken required checks until this end-to-end verification succeeds.
