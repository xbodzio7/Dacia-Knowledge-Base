$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest

$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$Archive = Join-Path $Root "striker-source-artifact.zip"
$ReceiptPath = Join-Path $Root "verified-input-bundle-receipt.json"
$InputRoot = Join-Path $Root "input\page-text"
$OutputRoot = Join-Path $Root "candidates"
$ExpectedArchiveHash = "058dd3f370ab4f887d4f0d0997837dae3952fbc6e093db147482fb448b09a5c"
$ExpectedSourceHash = "d9e1e874ceaf2b65faf37650ad7be4b9a7c9710ee1d09cbdee5856c286e62d35"

if (-not (Test-Path -LiteralPath $Archive -PathType Leaf)) { throw "Brak oryginalnego archiwum źródłowego." }
if (-not (Test-Path -LiteralPath $ReceiptPath -PathType Leaf)) { throw "Brak potwierdzenia pochodzenia źródła." }
$ActualArchiveHash = (Get-FileHash -LiteralPath $Archive -Algorithm SHA256).Hash.ToLowerInvariant()
if ($ActualArchiveHash -ne $ExpectedArchiveHash) { throw "Niezgodny SHA-256 archiwum źródłowego." }

$Receipt = Get-Content -LiteralPath $ReceiptPath -Raw -Encoding UTF8 | ConvertFrom-Json
if ($Receipt.source_code -ne "src_pl_striker_price_my26_20261102" -or
    $Receipt.source_sha256 -ne $ExpectedSourceHash -or
    [int]$Receipt.origin_artifact_id -ne 14963738199 -or
    $Receipt.origin_artifact_digest -ne "sha256:$ExpectedArchiveHash") {
    throw "Potwierdzenie pochodzenia nie odpowiada oczekiwanemu cennikowi Strikera."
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

Add-Type -AssemblyName System.IO.Compression
Add-Type -AssemblyName System.IO.Compression.FileSystem
$TempRoot = Join-Path $env:TEMP ("dkb-striker-" + [guid]::NewGuid().ToString("N"))
New-Item -ItemType Directory -Path $TempRoot | Out-Null
try {
    $Zip = [System.IO.Compression.ZipFile]::OpenRead($Archive)
    try {
        foreach ($Entry in $Zip.Entries) {
            $Name = $Entry.FullName.Replace("\", "/")
            if ([string]::IsNullOrWhiteSpace($Name) -or $Name.StartsWith("/") -or
                ($Name -split "/") -contains ".." -or $Name.Contains(":")) {
                throw "Niebezpieczna ścieżka w archiwum: $Name"
            }
            $Destination = [System.IO.Path]::GetFullPath((Join-Path $TempRoot ($Name.Replace("/", [System.IO.Path]::DirectorySeparatorChar))))
            $Prefix = [System.IO.Path]::GetFullPath($TempRoot) + [System.IO.Path]::DirectorySeparatorChar
            if (-not $Destination.StartsWith($Prefix, [StringComparison]::OrdinalIgnoreCase)) {
                throw "Ścieżka archiwum wychodzi poza katalog roboczy."
            }
        }
        [System.IO.Compression.ZipFileExtensions]::ExtractToDirectory($Zip, $TempRoot)
    } finally { $Zip.Dispose() }

    $PageDirs = @(Get-ChildItem -LiteralPath $TempRoot -Directory -Recurse | Where-Object { $_.Name -eq "page-text" })
    if ($PageDirs.Count -ne 1) { throw "Nie znaleziono jednoznacznego katalogu page-text w archiwum." }
    $PageDir = $PageDirs[0].FullName
    New-Item -ItemType Directory -Force -Path (Split-Path -Parent $InputRoot) | Out-Null
    New-Item -ItemType Directory -Force -Path $InputRoot | Out-Null

    foreach ($Page in $Receipt.page_text_files) {
        $SourcePage = Join-Path $PageDir $Page.file
        if (-not (Test-Path -LiteralPath $SourcePage -PathType Leaf)) { throw "Brak strony $($Page.file)." }
        $PageHash = (Get-FileHash -LiteralPath $SourcePage -Algorithm SHA256).Hash.ToLowerInvariant()
        $PageBytes = (Get-Item -LiteralPath $SourcePage).Length
        if ($PageHash -ne $Page.sha256 -or $PageBytes -ne [int64]$Page.size_bytes) {
            throw "Niezgodność sumy kontrolnej tekstu strony $($Page.file)."
        }
        Copy-Item -LiteralPath $SourcePage -Destination (Join-Path $InputRoot $Page.file) -Force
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
} finally {
    if (Test-Path -LiteralPath $TempRoot) { Remove-Item -LiteralPath $TempRoot -Recurse -Force }
}
