$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$Python = Get-Command python -ErrorAction SilentlyContinue
if (-not $Python) {
    throw "Python 3.10+ is required. Install Python and retry."
}
& $Python.Source (Join-Path $Root "tools/dkb_ollama_candidate_batch_triage.py") --root $Root
if ($LASTEXITCODE -ne 0) {
    throw "Canonical Striker candidate triage failed (exit code $LASTEXITCODE)."
}
