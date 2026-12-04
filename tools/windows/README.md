# Windows Build and Unreal Engine Transfer Tools

These scripts replace legacy root-level Windows scripts that contained a developer-specific absolute path, private LAN endpoints, or destructive overwrite behavior.

## Security requirements

- Obtain Unreal Engine archives from an authorized source.
- Supply the SHA-256 digest through an independently trusted channel. A digest downloaded from the same untrusted endpoint does not establish authenticity.
- HTTPS is required by default. The explicit HTTP override is only for isolated transfer networks and does not replace digest verification.
- Download, transfer, and extraction operations refuse to overwrite existing destinations.
- Extraction verifies the archive digest before writing files and stages extraction in a temporary sibling directory.
- Never commit credentials, signed URLs, private endpoints, or production secrets.
- Visual Studio installation changes the host and must be run only with operator authorization.

## Build the Go API

    .\tools\windows\build-game-api.ps1

## Download and verify an authorized UE archive

    .\tools\windows\download-ue.ps1 -Uri 'https://downloads.example.invalid/Linux_Unreal_Engine_5.8.2.zip' -DestinationPath 'D:\Data\Linux_Unreal_Engine_5.8.2.zip' -Sha256 '<64-character digest from a trusted channel>'

## Transfer an existing archive

    .\tools\windows\transfer-ue.ps1 -SourcePath 'D:\Staging\Linux_Unreal_Engine_5.8.2.zip' -DestinationPath 'D:\Data\Linux_Unreal_Engine_5.8.2.zip' -Sha256 '<64-character digest from a trusted channel>'

## Extract a verified archive into a new directory

    .\tools\windows\extract-ue.ps1 -ArchivePath 'D:\Data\Linux_Unreal_Engine_5.8.2.zip' -DestinationPath 'D:\UnrealEngine-5.8' -Sha256 '<64-character digest from a trusted channel>'

## Install and verify Visual Studio C++ Build Tools

    .\tools\windows\install-vc-tools.ps1
    .\tools\windows\test-vs-installation.ps1

Use the PowerShell WhatIf parameter on commands supporting ShouldProcess to preview host modifications.
