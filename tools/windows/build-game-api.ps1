[CmdletBinding()]
param([Parameter()][string]$RepositoryRoot = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path)
$ErrorActionPreference = "Stop"
$go = Get-Command go -ErrorAction Stop
$servicePath = Join-Path $RepositoryRoot "services\game-api"
if (-not (Test-Path -LiteralPath $servicePath -PathType Container)) { throw "Go service directory not found: $servicePath" }
Push-Location $servicePath
try {
    & $go.Source build -trimpath ./cmd/server
    if ($LASTEXITCODE -ne 0) { throw "go build failed with exit code $LASTEXITCODE" }
    & $go.Source vet ./...
    if ($LASTEXITCODE -ne 0) { throw "go vet failed with exit code $LASTEXITCODE" }
    & $go.Source test ./...
    if ($LASTEXITCODE -ne 0) { throw "go test failed with exit code $LASTEXITCODE" }
    Write-Host "Go build, vet, and unit tests passed."
}
finally { Pop-Location }
