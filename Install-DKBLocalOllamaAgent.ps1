$ErrorActionPreference = "Stop"
$taskName = "DKB Local Ollama Worker"
$root = $PSScriptRoot
$agent = Join-Path $root "tools\dkb_local_ollama_agent.py"
$launcher = Join-Path $root "Start-DKBLocalOllamaAgent.ps1"
$pythonCommand = Get-Command python -ErrorAction Stop
$python = $pythonCommand.Source

if (-not (Test-Path -LiteralPath $agent -PathType Leaf)) {
    throw "Local DKB Ollama agent is missing: $agent"
}
if (-not (Test-Path -LiteralPath $launcher -PathType Leaf)) {
    throw "Local DKB Ollama launcher is missing: $launcher"
}
$versionText = (& $python --version 2>&1 | Out-String).Trim()
if ($versionText -notmatch "Python 3\.(1[0-9]|[2-9][0-9])") {
    throw "Python 3.10 or newer is required. Detected: $versionText"
}
try {
    $tags = Invoke-RestMethod -Uri "http://127.0.0.1:11434/api/tags" -TimeoutSec 5
}
catch {
    throw "Ollama is not reachable at 127.0.0.1:11434. Start Ollama and retry."
}
$modelFound = @($tags.models | Where-Object { $_.name -eq "qwen2.5:7b-instruct" -or $_.name -like "qwen2.5:7b-instruct:*" }).Count -gt 0
if (-not $modelFound) {
    throw "Required local model qwen2.5:7b-instruct is not installed."
}
New-Item -ItemType Directory -Force -Path (Join-Path $root "agent-inbox") | Out-Null
New-Item -ItemType Directory -Force -Path (Join-Path $root "agent-state") | Out-Null
New-Item -ItemType Directory -Force -Path (Join-Path $root "agent-logs") | Out-Null
$taskTemplate = Join-Path $root "tools\templates\striker-my26-local-ollama-task.json"
$taskInboxPath = Join-Path $root "agent-inbox\striker-my26-20261102.json"
if (-not (Test-Path -LiteralPath $taskInboxPath)) {
    if (-not (Test-Path -LiteralPath $taskTemplate -PathType Leaf)) {
        throw "Initial Striker task template is missing: $taskTemplate"
    }
    Copy-Item -LiteralPath $taskTemplate -Destination $taskInboxPath
    Write-Host "Initial Striker MY26 task added to the local agent inbox."
}
else {
    Write-Host "Existing local inbox task preserved; no task file was overwritten."
}
$arguments = '-NoProfile -NonInteractive -ExecutionPolicy Bypass -File "' + $launcher + '"'
$action = New-ScheduledTaskAction -Execute "powershell.exe" -Argument $arguments -WorkingDirectory $root
$trigger = New-ScheduledTaskTrigger -AtLogOn -User $env:USERNAME
$settings = New-ScheduledTaskSettingsSet -MultipleInstances IgnoreNew -ExecutionTimeLimit ([TimeSpan]::Zero) -RestartCount 3 -RestartInterval (New-TimeSpan -Minutes 1)
Register-ScheduledTask -TaskName $taskName -Action $action -Trigger $trigger -Settings $settings -User $env:USERNAME -RunLevel Limited -Force | Out-Null
Start-ScheduledTask -TaskName $taskName
Write-Host "DKB Local Ollama Worker installed and started."
Write-Host "It runs in your Windows user session, polls the local task inbox every 60 seconds, and resumes from saved page outputs."
Write-Host "Progress log: $(Join-Path $root 'agent-logs\worker.log')"
Write-Host "To stop it: Stop-ScheduledTask -TaskName '$taskName'"
Write-Host "To remove it: Unregister-ScheduledTask -TaskName '$taskName' -Confirm:$false"
