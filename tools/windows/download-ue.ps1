[CmdletBinding(SupportsShouldProcess)]
param(
    [Parameter(Mandatory)][uri]$Uri,
    [Parameter(Mandatory)][string]$DestinationPath,
    [Parameter(Mandatory)][ValidatePattern("^[A-Fa-f0-9]{64}$")][string]$Sha256,
    [Parameter()][switch]$AllowInsecureHttp
)
$ErrorActionPreference = "Stop"
if ($Uri.Scheme -ne "https" -and -not ($AllowInsecureHttp -and $Uri.Scheme -eq "http")) {
    throw "HTTPS is required. The insecure HTTP override is limited to isolated transfer networks with an independently verified digest."
}
$destination = [System.IO.Path]::GetFullPath($DestinationPath)
$parent = Split-Path -Parent $destination
if (-not (Test-Path -LiteralPath $parent -PathType Container)) { New-Item -ItemType Directory -Path $parent -Force | Out-Null }
if (Test-Path -LiteralPath $destination) { throw "Destination already exists. Select a new path; existing artifacts are never overwritten." }
if ($PSCmdlet.ShouldProcess($destination, "Download and verify Unreal Engine archive")) {
    $temporary = Join-Path $parent (".ue-download-" + [guid]::NewGuid().ToString("N") + ".tmp")
    try {
        Invoke-WebRequest -Uri $Uri -OutFile $temporary
        $actual = (Get-FileHash -LiteralPath $temporary -Algorithm SHA256).Hash
        $expected = $Sha256.ToUpperInvariant()
        if ($actual -ne $expected) { throw "SHA-256 mismatch. Expected $expected; received $actual. Artifact rejected." }
        Move-Item -LiteralPath $temporary -Destination $destination
        Write-Host "Verified archive saved to: $destination"
        Write-Host "SHA256: $actual"
    }
    finally { if (Test-Path -LiteralPath $temporary) { Remove-Item -LiteralPath $temporary -Force } }
}
