# Skport_Signin

**English** · [繁體中文](./README.zh-TW.md)　|　[Download for Windows](https://github.com/mimi-labs124/Skport_Signin/releases/latest/download/Skport_Signin-Windows-onedir.zip) · [Release notes and SHA-256](https://github.com/mimi-labs124/Skport_Signin/releases/latest)

Automate daily SKPORT sign-ins for Arknights: Endfield, Arknights, or both on Windows. This is an unofficial tool.

**Set up the task once, then close the dashboard.** Windows runs sign-in in the background at logon and at the scheduled times. Each run exits when finished. With default settings, normal runs open no dashboard, console or browser window.

## Choose your setup

The v0.5.0 dashboard is available in Traditional Chinese only. The command line and guided installer are in English. Both routes use the same scheduler.

Download the [onedir ZIP](https://github.com/mimi-labs124/Skport_Signin/releases/latest/download/Skport_Signin-Windows-onedir.zip) and extract the entire archive to a permanent folder. The Windows build includes Python. Choose **one** of these routes.

### English guided setup

1. Run **install_skport_signin.bat** to initialize settings and install Chromium.
2. Choose your games. When prompted to capture a session, answer **Y**. Sign in through the browser, then press Enter in the installer. Repeat for each selected game.
3. Answer **Y** to register the Windows task and approve the permission prompt. You can now close the installer.
4. To check today's result immediately, run **run_signin.bat**. Completed sites are skipped.

### Traditional Chinese dashboard

1. Open **Skport.exe**. Select **安裝 Chromium** unless the browser already shows **已安裝**.
2. Endfield is enabled by default. Select **啟用** for Arknights if desired. Select **登入** for each game, finish signing in through the browser, then confirm in the dialog.
3. Select **立即簽到** to sign in now. Look for **已完成** beside each game.
4. Select **設定排程** and approve the Windows prompt. Once **自動簽到** shows the next run, close the dashboard.

> Opening the dashboard or running a manual sign-in alone does not register a task. If the next run is already shown, setup is complete.

![Example dashboard with two completed games and the next scheduled run](https://raw.githubusercontent.com/mimi-labs124/Skport_Signin/v0.5.0/docs/dashboard.png)

## After setup

| Situation | What to expect |
| --- | --- |
| Windows logon, noon and 20:00 | Runs use Windows local time. Daily triggers can be delayed up to 90 seconds. The Windows account that registered the task must be signed in. |
| PC asleep or turned off | Windows can catch up on a missed run when the task becomes available. |
| Failed sign-in | Windows retries up to three times, 15 minutes apart. Errors and expired sessions may trigger a desktop notification. |
| Pause or resume | Disable or enable `Skport_Signin Sign-In` in the Windows Task Scheduler Library. |

## When to return

- **Check a result** with **更新狀態** (refresh) or **開啟紀錄** (open logs). For **請重新登入**, sign in again for that game or run `capture_session.bat`.
- **Change games** with **啟用** (enable) or **停用** (disable). The task reads the same configuration on every run. Each site has an `enabled: true/false` setting and its own same-day completion state.
- **Upgrade from v0.4.x or change paths** by registering once from the new location. **其他版本或設定** indicates that the existing task points elsewhere. Registering again replaces the task with the same name.

Keep both executables and the rest of the extracted folder together. Packaged data stays in `%LOCALAPPDATA%\Skport_Signin`. Source installs use the repository folder by default. Keep settings, logs and browser profiles private. Changes to SKPORT can affect automation.

## Further reading

[Source setup, CLI and troubleshooting](https://github.com/mimi-labs124/Skport_Signin/blob/main/docs/usage.md) · [Security](./SECURITY.md) · [Changelog](https://github.com/mimi-labs124/Skport_Signin/blob/main/CHANGELOG.md) · [Contributing](https://github.com/mimi-labs124/Skport_Signin/blob/main/CONTRIBUTING.md) · [Support MimiLab on Ko-fi](https://ko-fi.com/mimilab)
