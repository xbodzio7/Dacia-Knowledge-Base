$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest

$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$ReceiptPath = Join-Path $Root "verified-input-bundle-receipt.json"
$InputRoot = Join-Path $Root "input\page-text"
$OutputRoot = Join-Path $Root "candidates"
$ExpectedSourceHash = "d9e1e874ceaf2b65faf37650ad7be4b9a7c9710ee1d09cbdee5856c286e62d35"
$ExpectedArtifactHash = "sha256:058dd3f3708ab4f887d4f0d0997837dae3952fbc6e093db147482fb448b09a5c"

if (-not (Test-Path -LiteralPath $ReceiptPath -PathType Leaf)) { throw "Brak potwierdzenia pochodzenia źródła." }
if (-not (Test-Path -LiteralPath $InputRoot -PathType Container)) { throw "Brak przygotowanego katalogu tekstów stron." }

$Receipt = Get-Content -LiteralPath $ReceiptPath -Raw -Encoding UTF8 | ConvertFrom-Json
if ($Receipt.source_code -ne "src_pl_striker_price_my26_20261102" -or
    $Receipt.source_sha256 -ne $ExpectedSourceHash -or
    [int]$Receipt.origin_artifact_id -ne 14963738199 -or
    $Receipt.origin_artifact_digest -ne $ExpectedArtifactHash) {
    throw "Potwierdzenie pochodzenia nie odpowiada oczekiwanemu cennikowi Strikera."
}

foreach ($Page in $Receipt.page_text_files) {
    $SourcePage = Join-Path $InputRoot $Page.file
    if (-not (Test-Path -LiteralPath $SourcePage -PathType Leaf)) { throw "Brak strony $($Page.file)." }
    $PageHash = (Get-FileHash -LiteralPath $SourcePage -Algorithm SHA256).Hash.ToLowerInvariant()
    $PageBytes = (Get-Item -LiteralPath $SourcePage).Length
    if ($PageHash -ne $Page.sha256 -or $PageBytes -ne [int64]$Page.size_bytes) {
        throw "Niezgodność sumy kontrolnej tekstu strony $($Page.file)."
    }
}

$Python = Get-Command python -ErrorAction SilentlyContinue
if (-not $Python) { throw "Nie znaleziono Python. Zainstaluj Python 3.10+ i uruchom ponownie." }
$VersionText = (& python --version 2>&1 | Out-String).Trim()
if ($LASTEXITCODE -ne 0 -or $VersionText -notmatch "Python 3\.(1[0-9]|[2-9][0-9])") {
    throw "Wymagany jest Python 3.10 lub nowszy. Wykryto: $VersionText"
}

try {
    $Tags = Invoke-RestMethod -Uri "http://127.0.0.1:11434/api/tags" -TimeoutSec 5
} catch {
    throw "Ollama nie odpowiada na localhost:11434. Uruchom Ollama i ponów skrypt."
}
if (-not ($Tags.models | Where-Object { $_.name -eq "qwen2.5:7b-instruct" -or $_.name -like "qwen2.5:7b-instruct*" })) {
    throw "Brak modelu qwen2.5:7b-instruct. Zainstaluj go poleceniem: ollama pull qwen2.5:7b-instruct"
}

$Runner = Join-Path $Root "tools\dkb_ollama_batch_runner.py"
if (-not (Test-Path -LiteralPath $Runner -PathType Leaf)) { throw "Brak lokalnego runnera DKB." }
$Manifest = Join-Path $Root "input\manifest.json"
$Out = Join-Path $Root "candidates"
New-Item -ItemType Directory -Force -Path $Out | Out-Null

& python $Runner --manifest $Manifest --page-text-dir $InputRoot --output-dir $Out --pages "1,2,3,4,5,6,7,8" --model "qwen2.5:7b-instruct" --base-url "http://127.0.0.1:11434" --timeout 300
if ($LASTEXITCODE -ne 0) { throw "Runner zakończył się błędem (kod $LASTEXITCODE)." }
Write-Host ""
Write-Host "Gotowe. Kandydaci zapisani w: $Out"
Write-Host "Dane główne DKB nie zostały zmienione."
