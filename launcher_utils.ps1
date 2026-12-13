function Invoke-HermesLogged([string]$Executable, [string[]]$Arguments) {
    # PowerShell 5 transforma stderr nativo em ErrorRecord; isso nao significa que o processo falhou.
    $ErrorActionPreference = 'Continue'
    $lines = @(& $Executable @Arguments 2>&1 | ForEach-Object {
        Write-Host ([string]$_)
        [string]$_
    })
    [pscustomobject]@{ ExitCode = $LASTEXITCODE; Output = ($lines -join "`n") }
}

function Get-CommandTokens([string]$CommandLine) {
    @([regex]::Matches($CommandLine, '"([^"]*)"|(\S+)') | ForEach-Object {
        if ($_.Groups[1].Success) { $_.Groups[1].Value } else { $_.Groups[2].Value }
    })
}

function Get-ProjectControllers($Processes, [string]$PythonPath, [string]$ScriptPath, [int]$Port) {
    $acceptedScripts = @($ScriptPath.Replace('\', '/'), 'Teste Gamepad/xbox_virtual_controller.py', 'xbox_virtual_controller.py')
    foreach ($entry in $Processes) {
        $arguments = @(Get-CommandTokens $entry.CommandLine)
        if ($arguments.Count -lt 3) { continue }
        if ($arguments[0].Replace('\', '/') -ine $PythonPath.Replace('\', '/')) { continue }
        if ($arguments[1].Replace('\', '/') -inotIn $acceptedScripts -or $arguments[2] -ine 'serve') { continue }
        $entryPort = 18080
        $entryHost = '127.0.0.1'
        for ($i = 3; $i -lt $arguments.Count; $i++) {
            if ($arguments[$i] -eq '--port' -and $i + 1 -lt $arguments.Count) { $entryPort = $arguments[++$i] }
            elseif ($arguments[$i] -like '--port=*') { $entryPort = $arguments[$i].Substring(7) }
            elseif ($arguments[$i] -eq '--host' -and $i + 1 -lt $arguments.Count) { $entryHost = $arguments[++$i] }
            elseif ($arguments[$i] -like '--host=*') { $entryHost = $arguments[$i].Substring(7) }
        }
        if ([string]$entryPort -eq [string]$Port -and $entryHost -eq '127.0.0.1') { $entry }
    }
}

function Get-ControllerFamily($Processes, [int]$OwnerId) {
    $ids = [System.Collections.Generic.HashSet[int]]::new()
    $currentId = $OwnerId
    while ($currentId -gt 0 -and -not $ids.Contains($currentId)) {
        $entry = @($Processes | Where-Object { $_.ProcessId -eq $currentId })
        if ($entry.Count -ne 1) { break }
        [void]$ids.Add($currentId)
        $currentId = [int]$entry[0].ParentProcessId
    }
    @($ids)
}

function Get-GamepadStatus([int]$Port = 18080) {
    $client = [Net.Sockets.TcpClient]::new()
    $connection = $null
    try {
        $connection = $client.BeginConnect('127.0.0.1', $Port, $null, $null)
        if (-not $connection.AsyncWaitHandle.WaitOne(1000)) { return $null }
        $client.EndConnect($connection)
        $stream = $client.GetStream()
        $stream.ReadTimeout = 1500
        $stream.WriteTimeout = 1500
        $bytes = [Text.Encoding]::UTF8.GetBytes("{`"cmd`":`"status`"}`n")
        $stream.Write($bytes, 0, $bytes.Length)
        $reader = [IO.StreamReader]::new($stream, [Text.Encoding]::UTF8)
        $reply = $reader.ReadLine() | ConvertFrom-Json -ErrorAction Stop
        if ($reply.ok -eq $true -and $reply.connected -eq $true -and $null -ne $reply.mapping) { return $reply }
        return $null
    } catch { return $null }
    finally {
        if ($connection) { $connection.AsyncWaitHandle.Close() }
        $client.Dispose()
    }
}

function Get-GamepadListeners([int]$Port) {
    @(Get-NetTCPConnection -State Listen -ErrorAction Stop | Where-Object { $_.LocalPort -eq $Port })
}

function Stop-VerifiedController($Entry, [string]$PythonPath, [string]$ScriptPath, [int]$Port) {
    $current = Get-CimInstance Win32_Process -Filter "ProcessId = $($Entry.ProcessId)" -ErrorAction Stop
    if (-not $current) { return }
    if ($current.CreationDate -ne $Entry.CreationDate -or
        @(Get-ProjectControllers @($current) $PythonPath $ScriptPath $Port).Count -ne 1) {
        throw "O PID $($Entry.ProcessId) mudou de identidade; encerramento cancelado."
    }
    Write-Host "Encerrando instancia antiga do controle: PID $($Entry.ProcessId)."
    Stop-Process -Id $current.ProcessId -Force -ErrorAction Stop
}

function Initialize-Gamepad([string]$PythonPath, [string]$ScriptPath, [int]$Port, [string]$LogDirectory) {
    $processes = @(Get-CimInstance Win32_Process -Filter "Name = 'python.exe' OR Name = 'pythonw.exe'" -ErrorAction Stop)
    $candidates = @(Get-ProjectControllers $processes $PythonPath $ScriptPath $Port)
    $listeners = @(Get-GamepadListeners $Port)
    $status = Get-GamepadStatus $Port
    $unknown = @($listeners | Where-Object { $_.OwningProcess -notin @($candidates.ProcessId) })
    if ($unknown.Count -gt 0) { throw "A porta $Port pertence a outro programa; nenhum processo dele sera encerrado." }

    $keep = @()
    if ($status) {
        if ($listeners.Count -eq 0) { throw 'O servidor mudou durante a verificacao. Clique novamente.' }
        $keep = @(Get-ControllerFamily $candidates $listeners[0].OwningProcess)
        Write-Host "GamePad ativo reutilizado: PID $($listeners[0].OwningProcess)."
    }
    $stale = @($candidates | Where-Object { $_.ProcessId -notin $keep })
    # Encerrar primeiro o filho evita deixar o Python real orfao do inicializador.
    foreach ($entry in @($stale | Sort-Object CreationDate -Descending)) {
        Stop-VerifiedController $entry $PythonPath $ScriptPath $Port
    }
    if ($status) {
        if (-not (Get-GamepadStatus $Port)) { throw 'O servidor reutilizado deixou de responder. Nenhum Hermes foi iniciado.' }
        return
    }
    if ($stale.Count -gt 0) { Start-Sleep -Milliseconds 300 }
    if (@(Get-GamepadListeners $Port).Count -gt 0) { throw "A porta $Port ainda esta ocupada." }

    Write-Host 'Iniciando um servidor do GamePad...'
    $started = Start-Process -FilePath $PythonPath -ArgumentList ('"{0}" serve --port {1}' -f $ScriptPath, $Port) `
        -WorkingDirectory (Split-Path -Parent $ScriptPath) -WindowStyle Hidden -PassThru `
        -RedirectStandardOutput (Join-Path $LogDirectory 'gamepad.stdout.log') `
        -RedirectStandardError (Join-Path $LogDirectory 'gamepad.stderr.log')
    for ($attempt = 0; $attempt -lt 20; $attempt++) {
        if (Get-GamepadStatus $Port) { Write-Host 'GamePad conectado.'; return }
        $started.Refresh()
        if ($started.HasExited) { break }
        Start-Sleep -Milliseconds 250
    }
    $remaining = @(Get-ProjectControllers @(Get-CimInstance Win32_Process -Filter "Name = 'python.exe' OR Name = 'pythonw.exe'") $PythonPath $ScriptPath $Port)
    foreach ($entry in @($remaining | Where-Object { $_.ProcessId -eq $started.Id -or $_.ParentProcessId -eq $started.Id })) {
        Stop-VerifiedController $entry $PythonPath $ScriptPath $Port
    }
    throw "O GamePad nao iniciou. Consulte gamepad.stderr.log em $LogDirectory."
}
