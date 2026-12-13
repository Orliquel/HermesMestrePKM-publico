import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import time
import unittest
import uuid


REPO = Path(__file__).resolve().parents[1]
POWERSHELL = Path(os.environ.get('SystemRoot', 'C:/Windows')) / 'System32/WindowsPowerShell/v1.0/powershell.exe'


@unittest.skipUnless(os.name == 'nt', 'Launcher Windows')
class LauncherTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='hermes-launcher-')
        self.root = Path(self.temp.name) / 'projeto com espaço'
        self.root.mkdir()
        self.env = dict(os.environ)
        self.env['PATH'] = str(self.root) + os.pathsep + self.env['PATH']
        self.env['HERMES_LAUNCHER_FIXTURE'] = str(self.root)
        for filename in ['iniciar_pokemon.ps1', 'iniciar_pokemon.bat', 'jogar_continuamente.ps1', 'launcher_utils.ps1']:
            shutil.copy2(REPO / filename, self.root / filename)
        supervisor = self.root / 'jogar_continuamente.ps1'
        supervisor.write_text(supervisor.read_text(encoding='utf-8').replace(
            'Local\\HermesMestrePKM-Supervisor', 'Local\\HermesMestrePKM-Test-' + uuid.uuid4().hex
        ), encoding='utf-8')
        controller = self.root / 'Teste Gamepad'
        (controller / '.venv/Scripts').mkdir(parents=True)
        (controller / '.venv/Scripts/python.exe').touch()
        (controller / 'xbox_virtual_controller.py').touch()
        self.hermes('@echo off\necho HERMES_TEST_HELP\nexit /b 0\n')

    def tearDown(self):
        self.temp.cleanup()

    def hermes(self, text):
        (self.root / 'hermes.cmd').write_text(text, encoding='ascii')

    def run_ps(self, command, timeout=15):
        return subprocess.run([str(POWERSHELL), '-NoProfile', '-ExecutionPolicy', 'Bypass', '-Command', command],
                              env=self.env, capture_output=True, text=True, errors='replace', timeout=timeout,
                              creationflags=subprocess.CREATE_NO_WINDOW)

    def helpers(self, script):
        prefix = ". (Join-Path $env:HERMES_LAUNCHER_FIXTURE 'launcher_utils.ps1'); $ErrorActionPreference='Stop'; "
        result = self.run_ps(prefix + script)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result

    def diagnostics(self):
        # A fixture supplies health; tests never touch the live GamePad or model.
        helpers = self.root / 'launcher_utils.ps1'
        with helpers.open('a', encoding='utf-8') as file:
            file.write('\nfunction Get-GamepadStatus { return @{ok=$true;connected=$true;mapping=@{}} }\n')
        return "& (Join-Path $env:HERMES_LAUNCHER_FIXTURE 'iniciar_pokemon.ps1') -Diagnostico; exit $LASTEXITCODE"

    def test_launches_child_in_same_console_with_spaces_and_transcript(self):
        result = self.run_ps(self.diagnostics())
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn('HERMES_TEST_HELP', result.stdout)
        self.assertIn('Diagnostico concluido', result.stdout)
        log = (self.root / 'iniciar_pokemon.log').read_text(encoding='utf-8-sig')
        self.assertIn('HERMES_TEST_HELP', log)

    def test_real_batch_entrypoint_passes_space_path(self):
        self.diagnostics()
        command = '""' + str(self.root / 'iniciar_pokemon.bat') + '" -Diagnostico"'
        result = subprocess.run('"' + os.environ['COMSPEC'] + '" /d /s /c ' + command, env=self.env,
                                capture_output=True, text=True, errors='replace', timeout=15,
                                creationflags=subprocess.CREATE_NO_WINDOW)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn('HERMES_TEST_HELP', result.stdout)

    def test_child_error_has_nonzero_exit_and_nonempty_log(self):
        self.hermes('@echo off\necho ERRO_SIMULADO\nexit /b 27\n')
        result = self.run_ps(self.diagnostics())
        self.assertEqual(result.returncode, 1)
        self.assertIn('codigo 27', result.stdout)
        self.assertIn('ERRO_SIMULADO', (self.root / 'iniciar_pokemon.log').read_text(encoding='utf-8-sig'))

    def test_missing_python_is_reported_before_starting_hermes(self):
        (self.root / 'Teste Gamepad/.venv/Scripts/python.exe').unlink()
        result = self.run_ps(self.diagnostics())
        self.assertEqual(result.returncode, 1)
        self.assertIn('Arquivo necessario nao encontrado', result.stdout)
        self.assertNotIn('HERMES_TEST_HELP', result.stdout)

    def test_native_stderr_is_visible_and_logged(self):
        self.hermes('@echo off\necho ERRO_STDERR 1>&2\nexit /b 27\n')
        result = self.run_ps(self.diagnostics())
        self.assertEqual(result.returncode, 1)
        self.assertIn('ERRO_STDERR', result.stdout + result.stderr)
        self.assertIn('ERRO_STDERR', (self.root / 'iniciar_pokemon.log').read_text(encoding='utf-8-sig'))

    def test_normal_supervisor_retries_three_failures(self):
        self.hermes('@echo off\necho TURNO_SIMULADO %*\nexit /b 27\n')
        with (self.root / 'launcher_utils.ps1').open('a', encoding='utf-8') as file:
            file.write('\nfunction Initialize-Gamepad {}\nfunction Get-CimInstance { @() }\nfunction Start-Sleep {}\n')
        result = self.run_ps("& (Join-Path $env:HERMES_LAUNCHER_FIXTURE 'iniciar_pokemon.ps1'); exit $LASTEXITCODE")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertEqual(result.stdout.count('TURNO_SIMULADO'), 3)
        self.assertIn('--continue HermesMestrePKM-Pokemon-Visual --create-if-missing', result.stdout)
        self.assertIn('Hermes falhou tres vezes', result.stdout)

    def test_second_click_cannot_launch_another_supervisor(self):
        self.hermes('@echo off\necho waiting>"%HERMES_LAUNCHER_FIXTURE%\\waiting.txt"\n'
                    'powershell.exe -NoProfile -Command "while (-not (Test-Path -LiteralPath ($env:HERMES_LAUNCHER_FIXTURE + \'\\release.txt\'))) { Start-Sleep -Milliseconds 100 }"\nexit /b 0\n')
        command = self.diagnostics()
        first = subprocess.Popen([str(POWERSHELL), '-NoProfile', '-ExecutionPolicy', 'Bypass', '-Command', command],
                                 env=self.env, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                 text=True, errors='replace', creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            deadline = time.monotonic() + 8
            while not (self.root / 'waiting.txt').exists() and time.monotonic() < deadline:
                time.sleep(.1)
            self.assertTrue((self.root / 'waiting.txt').exists())
            second = self.run_ps(command)
            self.assertEqual(second.returncode, 0)
            self.assertIn('ja esta aberto', second.stdout)
        finally:
            (self.root / 'release.txt').touch()
            first.communicate(timeout=8)

    def test_identifies_quoted_paths_and_preserves_parent_process(self):
        self.helpers(r'''
$py = 'C:/Jogo com espaco/.venv/Scripts/python.exe'
$controller = 'C:/Jogo com espaco/Teste Gamepad/xbox_virtual_controller.py'
$items = @(
    [pscustomobject]@{ProcessId=10;ParentProcessId=1;CommandLine=('"{0}" "Teste Gamepad/xbox_virtual_controller.py" serve' -f $py)},
    [pscustomobject]@{ProcessId=11;ParentProcessId=10;CommandLine=('"{0}" "{1}" serve' -f $py,$controller)},
    [pscustomobject]@{ProcessId=20;ParentProcessId=1;CommandLine=('"{0}" "{1}" serve --port 18081' -f $py,$controller)},
    [pscustomobject]@{ProcessId=30;ParentProcessId=1;CommandLine=('"C:/outro/python.exe" "{0}" serve' -f $controller)},
    [pscustomobject]@{ProcessId=40;ParentProcessId=1;CommandLine=('"{0}" "C:/outro/xbox_virtual_controller.py" serve' -f $py)},
    [pscustomobject]@{ProcessId=50;ParentProcessId=1;CommandLine=('"{0}" "{1}" status' -f $py,$controller)}
)
$found = @(Get-ProjectControllers $items $py $controller 18080)
if (($found.ProcessId -join ',') -ne '10,11') { throw 'Selecionou processo fora do projeto ou da porta.' }
$family = @(Get-ControllerFamily $found 11 | Sort-Object)
if (($family -join ',') -ne '10,11') { throw 'O inicializador legitimo seria descartado.' }
''')

    def test_healthy_server_reused_and_only_duplicate_family_stopped(self):
        self.helpers(r'''
$py = 'C:/jogo/.venv/Scripts/python.exe'
$controller = 'C:/jogo/Teste Gamepad/xbox_virtual_controller.py'
$script:items = @(10,11,20,21 | ForEach-Object {
    [pscustomobject]@{ProcessId=$_;ParentProcessId=$(if ($_ -in 11,21) {$_-1} else {1});
    CommandLine=('"{0}" "{1}" serve' -f $py,$controller);CreationDate=[datetime]'2026-09-13'}
})
$script:stopped = @()
function Get-CimInstance { param($ClassName,$Filter,$ErrorAction)
    if ($Filter -match '^ProcessId = (\d+)$') { $script:items | Where-Object ProcessId -eq $matches[1] } else {$script:items}
}
function Get-GamepadListeners { @([pscustomobject]@{OwningProcess=11}) }
function Get-GamepadStatus { @{ok=$true;connected=$true;mapping=@{}} }
function Stop-Process { param($Id,[switch]$Force,$ErrorAction) $script:stopped += $Id }
function Start-Process { throw 'Nao deve iniciar servidor quando ja existe um funcional.' }
Initialize-Gamepad $py $controller 18080 $env:HERMES_LAUNCHER_FIXTURE
if ((($script:stopped | Sort-Object) -join ',') -ne '20,21') { throw 'Limpeza atingiu a familia errada.' }
''')

    def test_unrelated_listener_is_not_terminated(self):
        result = self.helpers(r'''
function Get-CimInstance { @() }
function Get-GamepadListeners { @([pscustomobject]@{OwningProcess=999}) }
function Get-GamepadStatus { $null }
function Stop-Process { throw 'MATOU_PROCESSO' }
try { Initialize-Gamepad 'C:/jogo/python.exe' 'C:/jogo/xbox_virtual_controller.py' 18080 $env:HERMES_LAUNCHER_FIXTURE }
catch { if ($_.Exception.Message -notlike '*outro programa*') {throw}; Write-Output 'PORTA_PRESERVADA'; exit 0 }
throw 'Deveria recusar porta de outro programa.'
''')
        self.assertIn('PORTA_PRESERVADA', result.stdout)


if __name__ == '__main__':
    unittest.main(verbosity=2)
