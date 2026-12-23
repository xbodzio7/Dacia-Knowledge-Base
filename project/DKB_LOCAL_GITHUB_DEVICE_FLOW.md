# DKB local GitHub Device Flow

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

This helper is the authentication foundation only. It does not yet fetch or
publish tasks; the separate transport integration must bind API operations to
the repository installation and exact task/artifact provenance. The existing
Ollama worker remains credential-free and loopback-only.
