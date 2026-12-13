@echo off
setlocal
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0iniciar_pokemon.ps1" %*
set "launcherExit=%ERRORLEVEL%"
if not "%launcherExit%"=="0" (
    echo.
    echo Nao foi possivel iniciar o Hermes. O erro esta acima.
    echo Log: "%~dp0iniciar_pokemon.log"
    pause
)
exit /b %launcherExit%
