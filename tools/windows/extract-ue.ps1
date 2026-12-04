[CmdletBinding(SupportsShouldProcess)]
param(
    [Parameter(Mandatory)][string]$ArchivePath,
    [Parameter(Mandatory)][string]$DestinationPath,
    [Parameter(Mandatory)][ValidatePattern("^[A-Fa-f0-9]{64}$")][string]$Sha256
)
$ErrorActionPreference = "Stop"
$archive = (Resolve-Path -LiteralPath $ArchivePath -ErrorAction Stop).Path
$actual = (Get-FileHash -LiteralPath $archive -Algorithm SHA256).Hash
$expected = $Sha256.ToUpperInvariant()
if ($actual -ne $expected) { throw "Archive SHA-256 mismatch. Expected $expected; received $actual." }
$destination = [System.IO.Path]::GetFullPath($DestinationPath)
if (Test-Path -LiteralPath $destination) { throw "Destination already exists. Extraction will not delete or overwrite an existing Unreal Engine installation." }
$parent = Split-Path -Parent $destination
if (-not (Test-Path -LiteralPath $parent -PathType Container)) { New-Item -ItemType Directory -Path $parent -Force | Out-Null }
if ($PSCmdlet.ShouldProcess($destination, "Extract SHA-256-verified Unreal Engine archive")) {
    $staging = Join-Path $parent (".ue-extract-" + [guid]::NewGuid().ToString("N"))
    try {
        New-Item -ItemType Directory -Path $staging | Out-Null
        Expand-Archive -LiteralPath $archive -DestinationPath $staging
        Move-Item -LiteralPath $staging -Destination $destination
        Write-Host "Extraction completed: $destination"
    }
    finally { if (Test-Path -LiteralPath $staging) { Remove-Item -LiteralPath $staging -Recurse -Force } }
}
