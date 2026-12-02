[CmdletBinding(SupportsShouldProcess)]
param()
$ErrorActionPreference = "Stop"
$winget = Get-Command winget.exe -ErrorAction Stop
$arguments = @("install", "--id", "Microsoft.VisualStudio.2022.BuildTools", "--exact", "--source", "winget", "--silent", "--accept-source-agreements", "--accept-package-agreements", "--override", "--wait --passive --add Microsoft.VisualStudio.Workload.VCTools --includeRecommended")
if ($PSCmdlet.ShouldProcess("Visual Studio 2022 Build Tools with C++ workload", "Install using winget")) {
    & $winget.Source @arguments
    if ($LASTEXITCODE -ne 0) { throw "Visual Studio Build Tools installation failed with exit code $LASTEXITCODE" }
    Write-Host "Visual Studio Build Tools installation command completed."
}
