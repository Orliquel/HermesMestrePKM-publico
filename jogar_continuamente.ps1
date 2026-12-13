param([switch]$Diagnostico)
$ErrorActionPreference = 'Stop'
$projectRoot = $PSScriptRoot
$mutex = [Threading.Mutex]::new($false, 'Local\HermesMestrePKM-Supervisor')
$ownsMutex = $false
$transcribing = $false
$resultCode = 0
try {
    try { $ownsMutex = $mutex.WaitOne(0) } catch [Threading.AbandonedMutexException] { $ownsMutex = $true }
    if (-not $ownsMutex) {
        Write-Host 'O Hermes Pokemon ja esta aberto. Use a janela existente.'
        exit 0
    }
    Start-Transcript -LiteralPath (Join-Path $projectRoot 'iniciar_pokemon.log') -Append -ErrorAction Stop | Out-Null
    $transcribing = $true
    Write-Host 'Hermes Pokemon - preparando a partida...' -ForegroundColor Cyan
    . (Join-Path $projectRoot 'launcher_utils.ps1')
    $controllerScript = Join-Path $projectRoot 'Teste Gamepad\xbox_virtual_controller.py'
    $controllerPython = Join-Path $projectRoot 'Teste Gamepad\.venv\Scripts\python.exe'
    if (-not (Test-Path -LiteralPath $controllerPython -PathType Leaf)) {
        $controllerPython = Join-Path $projectRoot '.venv\Scripts\python.exe'
    }
    foreach ($required in @($controllerPython, $controllerScript)) {
        if (-not (Test-Path -LiteralPath $required -PathType Leaf)) { throw "Arquivo necessario nao encontrado: $required" }
    }
    $hermesCommand = Get-Command hermes -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
    $hermesPath = if ($hermesCommand) { $hermesCommand.Source } else { Join-Path $env:LOCALAPPDATA 'hermes\bin\hermes.exe' }
    if (-not (Test-Path -LiteralPath $hermesPath -PathType Leaf)) { throw "Hermes nao encontrado: $hermesPath" }

    if ($Diagnostico) {
        Write-Host "Hermes localizado: $hermesPath"
        $helpResult = Invoke-HermesLogged $hermesPath @('chat', '--help')
        if ($helpResult.ExitCode -ne 0) { throw "Hermes --help falhou com codigo $($helpResult.ExitCode)." }
        $health = Get-GamepadStatus 18080
        Write-Host "Controle responde: $([bool]$health). Diagnostico concluido; nenhuma partida iniciada."
    } else {
        $legacy = @(Get-CimInstance Win32_Process -Filter "Name = 'powershell.exe' OR Name = 'pwsh.exe'" | Where-Object {
            $tokens = @(Get-CommandTokens $_.CommandLine)
            $fileIndex = [Array]::IndexOf($tokens, '-File')
            $_.ProcessId -ne $PID -and $fileIndex -ge 0 -and $fileIndex + 1 -lt $tokens.Count -and
            $tokens[$fileIndex + 1].Replace('/', '\') -ieq (Join-Path $projectRoot 'jogar_continuamente.ps1')
        })
        if ($legacy.Count -gt 0) { Write-Host 'Um supervisor anterior ja esta aberto.'; exit 0 }
        Initialize-Gamepad $controllerPython $controllerScript 18080 $projectRoot
        Write-Host 'Hermes iniciado nesta janela. Pressione Ctrl+C para parar.' -ForegroundColor Cyan
        $request = 'Continue jogando Pokemon Emerald ate derrotar o primeiro ginasio. Leia JOGAR_POKEMON.md, estado_jogo.md e justificativa.md. Antes de qualquer captura, chame computer_use com action=list_windows. Em seguida chame computer_use com action=capture, app=mGBA (ou pid e window_id exatos da janela cujo titulo contem Pokemon Emerald); nunca use a janela cua-driver, Cua.AgentCursorOverlay, ChatGPT ou Program Manager. Depois de cada comando, capture novamente a mesma janela do mGBA antes de decidir. Na tela de nome, confirme a letra atual pela captura e use o comando grid_move --from <letra> --target <letra> para navegar na grade; nao calcule linhas manualmente nem use press para D-pad. Execute o subobjetivo possivel agora, observe o resultado e continue. Reutilize o jogo e o GamePad ja abertos. O controle usa TCP JSON ou a CLI, nao HTTP. Pare em caso de vitoria verificada, pedido de parada ou bloqueio concreto.'
        $failures = 0
        while ($true) {
            $turnResult = Invoke-HermesLogged $hermesPath @('chat', '--oneshot', '--in', $projectRoot, '--continue', 'HermesMestrePKM-Pokemon-Visual', '--create-if-missing', '--toolsets', 'hermes-cli,web', '--skills', 'xbox-virtual-controller', '--run-budget', '180', '--query', $request)
            # O wrapper hermes.exe pode devolver ExitCode vazio mesmo concluindo o turno.
            # Sem uma mensagem de erro explícita, isso é sucesso e não deve matar o ciclo.
            $turnCode = if ($null -eq $turnResult.ExitCode -or [string]::IsNullOrWhiteSpace([string]$turnResult.ExitCode)) { 0 } else { [int]$turnResult.ExitCode }
            if ($turnResult.Output -match '(?i)RateLimitError|HTTP 429|free-models-per-day') {
                throw 'O provedor do Hermes atingiu o limite diario do openrouter/free. Troque o modelo/provedor ou aguarde a renovacao do limite antes de reiniciar.'
            }
            if ($turnResult.Output -match '(?i)Parei no bloqueio concreto|permission denied|capture failed|bloqueio confirmado|bloqueio concreto registrado|nenhuma ação executada|nenhuma acao executada') {
                Write-Host 'Hermes registrou um bloqueio concreto; supervisor encerrado para evitar repeticao.' -ForegroundColor Yellow
                break
            }
            if ($turnCode -eq 0) { $failures = 0 } else { $failures++ }
            if ($failures -ge 3) { throw "Hermes falhou tres vezes (ultimo codigo: $turnCode). Corrija o erro mostrado acima antes de reiniciar." }
            Write-Host "Turno encerrado (codigo $turnCode). Retomando em 3 segundos..." -ForegroundColor DarkCyan
            Start-Sleep -Seconds 3
        }
    }
} catch {
    $resultCode = 1
    Write-Host ("ERRO: " + $_.Exception.Message) -ForegroundColor Red
    Write-Host $_.InvocationInfo.PositionMessage
    Write-Host "Consulte o log: $(Join-Path $projectRoot 'iniciar_pokemon.log')"
} finally {
    if ($transcribing) { Stop-Transcript | Out-Null }
    if ($ownsMutex) { $mutex.ReleaseMutex() }
    $mutex.Dispose()
}
exit $resultCode
