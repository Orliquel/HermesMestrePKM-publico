param([switch]$Diagnostico)
$ErrorActionPreference = 'Stop'
& (Join-Path $PSScriptRoot 'jogar_continuamente.ps1') -Diagnostico:$Diagnostico
exit $LASTEXITCODE
