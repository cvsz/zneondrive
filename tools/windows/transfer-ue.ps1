[CmdletBinding(SupportsShouldProcess)]
param(
    [Parameter(Mandatory)][string]$SourcePath,
    [Parameter(Mandatory)][string]$DestinationPath,
    [Parameter(Mandatory)][ValidatePattern("^[A-Fa-f0-9]{64}$")][string]$Sha256
)
$ErrorActionPreference = "Stop"
$source = (Resolve-Path -LiteralPath $SourcePath -ErrorAction Stop).Path
if (-not (Test-Path -LiteralPath $source -PathType Leaf)) { throw "Source must be a file: $source" }
$expected = $Sha256.ToUpperInvariant()
$sourceHash = (Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash
if ($sourceHash -ne $expected) { throw "Source SHA-256 mismatch. Expected $expected; received $sourceHash." }
$destination = [System.IO.Path]::GetFullPath($DestinationPath)
$parent = Split-Path -Parent $destination
if (-not (Test-Path -LiteralPath $parent -PathType Container)) { New-Item -ItemType Directory -Path $parent -Force | Out-Null }
if (Test-Path -LiteralPath $destination) { throw "Destination already exists. Existing artifacts are never overwritten." }
if ($PSCmdlet.ShouldProcess($destination, "Copy and verify Unreal Engine archive")) {
    $temporary = Join-Path $parent (".ue-transfer-" + [guid]::NewGuid().ToString("N") + ".tmp")
    try {
        Copy-Item -LiteralPath $source -Destination $temporary
        $copiedHash = (Get-FileHash -LiteralPath $temporary -Algorithm SHA256).Hash
        if ($copiedHash -ne $expected) { throw "Copied artifact SHA-256 mismatch. Expected $expected; received $copiedHash." }
        Move-Item -LiteralPath $temporary -Destination $destination
        Write-Host "Verified transfer: $destination"
        Write-Host "SHA256: $copiedHash"
    }
    finally { if (Test-Path -LiteralPath $temporary) { Remove-Item -LiteralPath $temporary -Force } }
}
