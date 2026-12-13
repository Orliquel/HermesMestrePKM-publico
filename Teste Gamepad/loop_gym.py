# Loop automático - missão: 1º ginásio Emerald
# Uso apenas xbox_virtual_controller.py (skill)
# Verifica a cada 10s via computer_use
# NÃO para até usuário dizer "para" ou chegar ao ginásio

import subprocess, time, sys
from pathlib import Path

P = Path(__file__).resolve().parent
PY = P / ".venv" / "Scripts" / "python.exe"
if not PY.is_file():
    PY = P.parent / ".venv" / "Scripts" / "python.exe"
if not PY.is_file():
    PY = Path(sys.executable)

while True:
    # Ação continua no jogo
    subprocess.run([str(PY), "xbox_virtual_controller.py", "tap", "--target", "a", "--duration", "0.15"], cwd=P, capture_output=True)
    time.sleep(8)
