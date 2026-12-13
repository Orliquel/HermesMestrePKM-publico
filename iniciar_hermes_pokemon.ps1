$ErrorActionPreference = 'Stop'
& hermes --in $PSScriptRoot --toolsets hermes-cli,web --skills xbox-virtual-controller
exit $LASTEXITCODE
