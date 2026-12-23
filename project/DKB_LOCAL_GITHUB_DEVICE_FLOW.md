# DKB local GitHub Device Flow and task transport

The local transport authenticates as the signed-in user through the DKB
GitHub App Device Flow. The workstation receives no App private key or client
secret. The public Client ID is embedded in the trusted helper.

## Initial authorization

Run from the extracted DKB local worker package in a Windows PowerShell
session:

```powershell
python .\tools\dkb_github_device_auth.py login
```

Open the displayed GitHub verification page and enter the one-time user code.
The helper polls GitHub at the interval returned by the Device Flow endpoint.
It requests `offline_access` so GitHub returns an expiring access token and a
rotating refresh token.

## Storage and renewal

The token pair and expiry metadata are encrypted with Windows DPAPI for the
current Windows user and stored under:

```
%LOCALAPPDATA%\DaciaKnowledgeBase\auth\github-device-token.dpapi
```

The access token is renewed before expiry. Every successful refresh replaces
the old refresh token with the newly issued one. Neither token is printed,
logged, placed in task JSON, or passed to Ollama. If the refresh token expires
or is revoked, the helper fails closed and requires a new Device Flow login.

Check authentication without displaying credentials:

```powershell
python .\tools\dkb_github_device_auth.py check
```

Remove local authentication:

```powershell
python .\tools\dkb_github_device_auth.py logout
```

## Task and result transport

The separate `tools/dkb_ae_github_transport.py` process owns GitHub credentials;
the local Ollama worker remains credential-free. Its commands are:

```powershell
python .\tools\dkb_ae_github_transport.py list
python .\tools\dkb_ae_github_transport.py fetch --task-id TASK_ID --work-root .
python .\tools\dkb_ae_github_transport.py submit --task-id TASK_ID --work-root .
```

The transport accepts only `DKB_AE_Local_Task_<task_id>` artifacts attached
to a successful workflow run on the repository's `main` branch. Before
extraction it compares the downloaded ZIP SHA-256 with GitHub's artifact API
digest, rejects unsafe ZIP members and unexpected files, validates the
canonical source provenance receipt, and verifies every retained page-text
hash and byte size. The task contract is strict and paths are rebound to a
dedicated task directory under the local worker root.

After the worker completes, submission accepts only the expected candidate
JSON files for non-empty task pages, rechecks source identity and each page's
input-text hash, and creates a new isolated result branch and PR containing
candidate outputs plus a hash-bound transport receipt. Existing result branches
are not overwritten. The PR is review-only: it does not create import
specifications, invoke an importer, or modify master data. Trusted AE must
independently verify the result provenance and run canonical triage.

**Integration boundary:** the local artifact transport and result-PR publisher
are implemented, but the trusted AE workflow that creates and publishes
`DKB_AE_Local_Task_*` artifacts is a separate pending integration step. Until
that producer is merged and exercised end-to-end, `list` may return no tasks.
No task should be manually fabricated or the completed Striker task rerun.

The six required PR checks and existing branch protection remain unchanged.
