from __future__ import annotations

import base64
import json
import shutil
import subprocess
from pathlib import Path

from skport_signin.runtime import RuntimeContext

DEFAULT_TASK_NAME = "Skport_Signin Sign-In"


def register_parser(subparsers) -> None:
    parser = subparsers.add_parser(
        "register-task",
        help="Register the Windows logon scheduled task.",
    )
    parser.add_argument(
        "--task-name",
        default=DEFAULT_TASK_NAME,
        help="Task Scheduler task name.",
    )
    parser.add_argument(
        "--delay-seconds",
        type=int,
        default=90,
        help="Random logon delay for the scheduled task.",
    )
    parser.add_argument(
        "--no-pause",
        action="store_true",
        help="Suppress the wrapper pause in the PowerShell registration script.",
    )
    parser.add_argument(
        "--run-now", action="store_true", help="Start the task once after registration."
    )
    parser.set_defaults(handler=handle_command)


def handle_command(args, runtime: RuntimeContext) -> int:
    powershell = shutil.which("powershell") or shutil.which("pwsh")
    if not powershell:
        runtime.stderr.write("Missing dependency: PowerShell was not found on PATH.\n")
        return 20

    script_path = find_registration_script(runtime)
    if not script_path.exists():
        runtime.stderr.write(f"Missing file: {script_path}\n")
        return 30

    if args.delay_seconds < 0 or '"' in args.task_name or not args.task_name.strip():
        runtime.stderr.write("Invalid task name or negative delay.\n")
        return 30

    paths = runtime.app_paths
    launch = json.dumps({
        "root": str(paths.bundle_root),
        "base": str(paths.base_dir),
        "config": str(paths.config_file),
        "executable": str(paths.executable_path),
        "packaged": paths.mode == "packaged",
    })
    command = [
        powershell,
        "-NoProfile",
        "-ExecutionPolicy",
        "Bypass",
        "-File",
        str(script_path),
        "-TaskName",
        args.task_name,
        "-DelaySeconds",
        str(args.delay_seconds),
        "-LaunchContext",
        base64.b64encode(launch.encode()).decode(),
    ]
    if getattr(args, "run_now", False):
        command.append("-RunNow")
    if args.no_pause:
        command.append("-NoPause")

    result = subprocess.run(
        command, check=False,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0) if args.no_pause else 0,
    )
    return result.returncode


def find_registration_script(runtime: RuntimeContext) -> Path:
    bundle_candidate = runtime.app_paths.bundle_root / "register_logon_task.ps1"
    if bundle_candidate.exists():
        return bundle_candidate
    return runtime.app_paths.resource_root / "register_logon_task.ps1"


