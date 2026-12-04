$ErrorActionPreference = "Stop"
$root = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
$tools = Join-Path $root "tools\windows"

$parseErrors = @()
Get-ChildItem -LiteralPath $tools -Filter "*.ps1" -File | ForEach-Object {
    $tokens = $null
    $errors = $null
    [System.Management.Automation.Language.Parser]::ParseFile($_.FullName, [ref]$tokens, [ref]$errors) | Out-Null
    if ($errors.Count -gt 0) {
        $parseErrors += $errors | ForEach-Object { "$($_.Extent.File):$($_.Extent.StartLineNumber): $($_.Message)" }
    }
}
if ($parseErrors.Count -gt 0) {
    throw ("PowerShell parse failures:" + [Environment]::NewLine + ($parseErrors -join [Environment]::NewLine))
}

$tempRoot = Join-Path ([System.IO.Path]::GetTempPath()) ("zneondrive-tooling-test-" + [guid]::NewGuid().ToString("N"))
New-Item -ItemType Directory -Path $tempRoot | Out-Null
try {
    $source = Join-Path $tempRoot "source.zip"
    [System.IO.File]::WriteAllText($source, "non-production test archive")
    $hash = (Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash
    $badHash = "0" * 64

    $existingTransfer = Join-Path $tempRoot "existing-transfer.zip"
    [System.IO.File]::WriteAllText($existingTransfer, "keep-existing")
    $threw = $false
    try {
        & (Join-Path $tools "transfer-ue.ps1") -SourcePath $source -DestinationPath $existingTransfer -Sha256 $hash
    } catch { $threw = $true }
    if (-not $threw) { throw "transfer-ue.ps1 did not refuse an existing destination" }
    if ([System.IO.File]::ReadAllText($existingTransfer) -ne "keep-existing") {
        throw "transfer-ue.ps1 modified an existing destination"
    }

    $badTransfer = Join-Path $tempRoot "bad-transfer.zip"
    $threw = $false
    try {
        & (Join-Path $tools "transfer-ue.ps1") -SourcePath $source -DestinationPath $badTransfer -Sha256 $badHash
    } catch { $threw = $true }
    if (-not $threw -or (Test-Path -LiteralPath $badTransfer)) {
        throw "transfer-ue.ps1 did not fail closed on a bad source digest"
    }

    $whatIfTransfer = Join-Path $tempRoot "whatif-transfer.zip"
    & (Join-Path $tools "transfer-ue.ps1") -SourcePath $source -DestinationPath $whatIfTransfer -Sha256 $hash -WhatIf
    if (Test-Path -LiteralPath $whatIfTransfer) { throw "transfer-ue.ps1 -WhatIf created an output file" }

    $existingExtract = Join-Path $tempRoot "existing-install"
    New-Item -ItemType Directory -Path $existingExtract | Out-Null
    $threw = $false
    try {
        & (Join-Path $tools "extract-ue.ps1") -ArchivePath $source -DestinationPath $existingExtract -Sha256 $hash
    } catch { $threw = $true }
    if (-not $threw -or -not (Test-Path -LiteralPath $existingExtract -PathType Container)) {
        throw "extract-ue.ps1 did not preserve and refuse an existing installation"
    }

    $badExtract = Join-Path $tempRoot "bad-install"
    $threw = $false
    try {
        & (Join-Path $tools "extract-ue.ps1") -ArchivePath $source -DestinationPath $badExtract -Sha256 $badHash
    } catch { $threw = $true }
    if (-not $threw -or (Test-Path -LiteralPath $badExtract)) {
        throw "extract-ue.ps1 did not fail closed on a bad archive digest"
    }

    $httpDownload = Join-Path $tempRoot "http-download.zip"
    $threw = $false
    try {
        & (Join-Path $tools "download-ue.ps1") -Uri "http://example.invalid/archive.zip" -DestinationPath $httpDownload -Sha256 $badHash
    } catch { $threw = $true }
    if (-not $threw -or (Test-Path -LiteralPath $httpDownload)) {
        throw "download-ue.ps1 did not reject HTTP by default"
    }

    Write-Host "PowerShell parser and safe-failure tests passed."
}
finally {
    Remove-Item -LiteralPath $tempRoot -Recurse -Force -ErrorAction SilentlyContinue
}
