"""Double-click launcher for a Windows source checkout."""

import ctypes
import subprocess
from pathlib import Path

root = Path(__file__).resolve().parent
python = root / ".venv" / "Scripts" / "pythonw.exe"
try:
    subprocess.Popen([str(python), "-m", "skport_signin", "dashboard"], cwd=root)
except OSError:
    ctypes.windll.user32.MessageBoxW(
        0,
        "請先執行 install_skport_signin.bat 安裝環境。\n"
        "Run install_skport_signin.bat to set up the environment.",
        "SKPORT",
        16,
    )
