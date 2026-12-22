$ErrorActionPreference = "Stop"
$root = $PSScriptRoot
$python = (Get-Command python -ErrorAction Stop).Source
$agent = Join-Path $root "tools\dkb_local_ollama_agent.py"
$logDir = Join-Path $root "agent-logs"
$logPath = Join-Path $logDir "worker.log"
New-Item -ItemType Directory -Force -Path $logDir | Out-Null
if (-not (Test-Path -LiteralPath $agent -PathType Leaf)) {
    throw "Local DKB Ollama agent is missing: $agent"
}
Set-Location -LiteralPath $root
Start-Transcript -Path $logPath -Append | Out-Null
try {
    & $python $agent --work-root $root --task-dir "agent-inbox" --poll-seconds 60
    if ($LASTEXITCODE -ne 0) {
        throw "Local DKB Ollama agent exited with code $LASTEXITCODE"
    }
}
finally {
    Stop-Transcript | Out-Null
}
