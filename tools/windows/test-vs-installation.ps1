[CmdletBinding()]
param()
$ErrorActionPreference = "Stop"
$programFilesX86 = [Environment]::GetEnvironmentVariable("ProgramFiles(x86)")
$candidates = @((Join-Path $env:ProgramFiles "Microsoft Visual Studio\Installer\vswhere.exe"),(Join-Path $programFilesX86 "Microsoft Visual Studio\Installer\vswhere.exe")) | Where-Object { $_ -and (Test-Path -LiteralPath $_ -PathType Leaf) }
if (-not $candidates) { throw "vswhere.exe was not found. Install Visual Studio Installer or Build Tools." }
$vswhere = $candidates[0]
$component = "Microsoft.VisualStudio.Component.VC.Tools.x86.x64"
$installation = & $vswhere -latest -products "*" -requires $component -property installationPath
if ($LASTEXITCODE -ne 0 -or -not $installation) { throw "No Visual Studio installation with the x86/x64 C++ toolset was found." }
$installation = $installation.Trim()
$msbuild = Join-Path $installation "MSBuild\Current\Bin\MSBuild.exe"
if (-not (Test-Path -LiteralPath $msbuild -PathType Leaf)) { throw "MSBuild.exe was not found under the selected installation: $installation" }
$compiler = & $vswhere -latest -products "*" -requires $component -find "VC\Tools\MSVC\**\bin\Hostx64\x64\cl.exe"
if ($LASTEXITCODE -ne 0 -or -not $compiler) { throw "The x64 MSVC compiler cl.exe was not found." }
Write-Host "Visual Studio installation: $installation"
Write-Host "MSBuild: $msbuild"
Write-Host "MSVC compiler: $($compiler[0])"
Write-Host "Visual Studio C++ toolchain verification passed."
