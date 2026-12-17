# Windows setup and command reference

[Quick start](../README.md) · [繁體中文](./usage.zh-TW.md) · [Packaging](./packaging.md)

## Which file should I open?

| File | Purpose |
| --- | --- |
| `Skport.exe` | Open the English or Traditional Chinese dashboard. The scheduled task passes `run` to the same program to run in the background. |
| `skport_signin.exe` | Run English commands in PowerShell. |
| `install_skport_signin.bat` | Install prerequisites and start guided setup in English. |
| `setup_windows.bat` | Prepare the environment, configuration and Chromium only. |
| `capture_session.bat` | Sign in through the browser for enabled games. |
| `run_signin.bat` | Run once with a console. |
| `register_logon_task.bat` | Register or replace the default Windows task. |

The two release ZIPs include both executables. **onedir** shares the `_internal` folder and starts faster. **onefile** extracts each executable at launch. Keep the extracted files together. Both need a separate Chromium download.

## Dashboard language

The **Language** menu in the upper right switches the dashboard immediately. **System default** reads the Windows display language at startup. Chinese languages use Traditional Chinese and other languages use English. To override the system, select **English** or **繁體中文**. To resume automatic selection, choose **System default** or **跟隨系統**.

The preference is stored in `state/dashboard-language.txt` under the data directory. A missing or invalid preference restores automatic selection. This choice affects the dashboard only. The CLI remains in English and the Windows permission prompt follows Windows settings.

## Set up without the dashboard

The English installer covers these steps. For manual setup, open PowerShell in the extracted folder. On a fresh install, the following commands enable both games. Omit the third command to keep just Endfield.

```powershell
.\skport_signin.exe init
.\skport_signin.exe doctor --install-browser
.\skport_signin.exe configure-sites --enable-site arknights
.\skport_signin.exe capture-session
.\skport_signin.exe run
.\skport_signin.exe register-task --no-pause
```

- `init` keeps an existing configuration. `init --force` overwrites it.
- `capture-session` opens each enabled game. Finish signing in before pressing Enter. Add `--site endfield` or `--site arknights` to update just one.
- `register-task` needs Windows approval and replaces a task of the same name. Add `--run-now` to start it after registration. The dashboard checks only the default task name.
- To use the interactive prompts again, run `.\skport_signin.exe setup --interactive`.

## Run from source

Use Python 3.11 or newer. Run `install_skport_signin.bat` at the repository root to create or reuse `.venv`. To open the dashboard afterwards, double-click `Dashboard.pyw` with Tk installed. For commands, replace `.\skport_signin.exe` with the virtual environment's Python invocation.

```powershell
.\.venv\Scripts\python.exe -m skport_signin --help
.\.venv\Scripts\python.exe -m skport_signin dashboard
```

The standard source task uses `pythonw.exe` and the packaged task uses `Skport.exe`. Both invoke `run` and exit. Neither requires the dashboard to stay open. If a window appears, check the task action for an older PowerShell launcher and register again from the intended installation. The browser is hidden by default with `headless` set to `true`. Interactive login always opens a browser.

## Check a run

```powershell
Get-ScheduledTaskInfo -TaskName 'Skport_Signin Sign-In' |
    Select-Object LastRunTime, LastTaskResult, NextRunTime
```

A result of `0` means the command completed successfully. Check the daily log to distinguish a new sign-in from a skipped game. Windows uses local time for triggers. The configuration's `timezone` (default `Asia/Taipei`) determines which day counts as today.

| Result or symptom | What to do |
| --- | --- |
| `SUCCESS`, `ALREADY_DONE`, `SKIPPED_ALREADY_COMPLETED` | No action needed. That game is complete for the day. |
| `SESSION_EXPIRED` or missing browser profile | Run `capture-session --site` with the game key, then `run`. |
| `ERROR` or code `10` | Inspect the daily log and network connection. Failed games can be retried the same day. |
| Missing Chromium or code `20` | Check dependencies with `doctor --json`. Use `doctor --install-browser` for Chromium. |
| Code `30` | Check configuration, file permissions and state files. One damaged state file can leave the other game working. |
| No next run | Check that the task exists, is enabled and points to this installation. The Windows user must be signed in for it to run. |

## Settings and diagnostics

Append these arguments to the CLI command. Use `--help` after a command for its options.

| Arguments | Effect |
| --- | --- |
| `configure-sites --enable-site endfield --disable-site arknights` | Enable only Endfield among the two built-in games. |
| `configure-sites --enable-site arknights --share-arknights-profile` | Use the Endfield browser profile for Arknights. Choose this only if both games use the same account. |
| `run --dry-run --force` | Preview every enabled game without launching the browser. |
| `run --force` | Make a live attempt even for games already completed today. |
| `paths --json` | Show resolved data paths. |
| `doctor --json` | Report configuration validity, writable directories, browser and profile availability. This does not verify an active login. |

Packaged data defaults to `%LOCALAPPDATA%\Skport_Signin`. Source data defaults to the repository root. Global options go **before** the command. For example, `.\skport_signin.exe --base-dir "D:\SKPORT Data" paths` prints paths for that base.

| Location | Highest priority first |
| --- | --- |
| Data directory | `--base-dir` → `SKPORT_SIGNIN_BASE_DIR` → mode default |
| Settings file | `--config` → `SKPORT_SIGNIN_CONFIG` → `config/settings.json` under the data directory |

Relative paths inside settings resolve from the settings file's folder. See the [example](../config/settings.example.json). By default, daily logs are in `logs/` and completion records in `state/`. Packaged profiles are in `browser-profile/` and Chromium in `runtime/playwright-browsers/`. Source profiles default to folders under `state/`. Keep these files private and [redact diagnostic output](../SECURITY.md) before sharing.
