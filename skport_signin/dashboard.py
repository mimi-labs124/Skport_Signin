"""Windows dashboard. Keep Tk optional for CLI-only environments."""

from __future__ import annotations

import os
import subprocess
from pathlib import Path
from typing import NamedTuple

from skport_signin import __version__
from skport_signin.daily_gate import load_state
from skport_signin.default_settings import write_default_settings
from skport_signin.errors import StateFileError
from skport_signin.statuses import SESSION_EXPIRED, TERMINAL_STATUSES

INK, MUTED, TEAL, WARN = "#102c37", "#506674", "#006d61", "#a34117"
BG, PAPER, TINT = "#eef3f5", "#ffffff", "#def3ee"
HIDDEN = getattr(subprocess, "CREATE_NO_WINDOW", 0)


class Status(NamedTuple):
    text: str
    color: str
    complete: bool = False


def site_status(path: Path, today: str) -> Status:
    try:
        state = load_state(path)
    except (StateFileError, OSError):
        return Status("狀態檔異常", WARN)
    if state.last_attempt_date != today:
        return Status("尚未簽到", MUTED)
    if state.last_status == SESSION_EXPIRED:
        return Status("請重新登入", WARN)
    if state.last_status not in TERMINAL_STATUSES:
        return Status("待重試", WARN)
    return Status("已完成  " + (state.updated_at or "")[11:16], TEAL, True)


def schedule_status(paths):
    script = r"""
    $ErrorActionPreference='Stop'
    $s=New-Object -ComObject Schedule.Service
    $s.Connect()
    try { $t=$s.GetFolder('\').GetTask('Skport_Signin Sign-In') }
    catch { if ($_.Exception.HResult -eq -2147024894) {exit 2}; throw }
    if (-not $t.Enabled) {exit 3}
    $a=$t.Definition.Actions.Item(1)
    if ($a.WorkingDirectory -ne $env:CHECK_ROOT -or
        -not $a.Arguments.Contains($env:CHECK_CONFIG)) {exit 4}
    $t.NextRunTime.ToString('MM/dd HH:mm')
    """
    result = subprocess.run(
        ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", script],
        env={
            **os.environ,
            "CHECK_ROOT": str(paths.bundle_root),
            "CHECK_CONFIG": str(paths.config_file),
        },
        capture_output=True,
        timeout=12,
        creationflags=HIDDEN,
    )
    if result.returncode:
        return {2: "尚未設定", 3: "已停用", 4: "其他版本或設定"}.get(
            result.returncode, "無法讀取排程"
        )
    return "下次  " + result.stdout.decode("ascii", errors="replace").strip()


def install(paths):
    cli = paths.bundle_root / "skport_signin.exe"
    if paths.mode == "source":
        python = paths.executable_path.with_name("python.exe")
        cmd = [str(python), "-m", "skport_signin"]
    else:
        cmd = [str(cli)]
    return subprocess.run(
        [
            *cmd,
            "--base-dir",
            str(paths.base_dir),
            "--config",
            str(paths.config_file),
            "doctor",
            "--install-browser",
        ],
        cwd=paths.bundle_root,
        creationflags=HIDDEN,
        check=False,
    ).returncode


def show_dashboard(args, runtime):
    import tkinter as tk
    from tkinter import messagebox

    from skport_signin.panel import Panel

    if os.name == "nt":
        import ctypes

        ctypes.windll.user32.SetProcessDPIAware()
    root = tk.Tk()
    root.title(f"SKPORT  ·  每日簽到    {__version__}")
    try:
        write_default_settings(runtime.app_paths)
        panel = Panel(root, runtime)
        root.protocol("WM_DELETE_WINDOW", panel.close)
    except Exception as exc:
        root.withdraw()
        messagebox.showerror("無法載入設定", str(exc), parent=root)
        root.destroy()
        return 30
    root.mainloop()
    return 0
