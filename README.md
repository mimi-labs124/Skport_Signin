# Skport_Signin

**English** · [繁體中文](./README.zh-TW.md)　|　[Download for Windows](https://github.com/mimi-labs124/Skport_Signin/releases/latest/download/Skport_Signin-Windows-onedir.zip) · [Release notes and SHA-256](https://github.com/mimi-labs124/Skport_Signin/releases/latest)

Automate daily SKPORT sign-ins for Arknights: Endfield, Arknights, or both on Windows. This is an unofficial tool.

**Set up the task once, then close the dashboard.** Windows runs sign-in in the background at logon and at the scheduled times. Each run exits when finished. With default settings, normal runs open no dashboard, console or browser window.

## Quick start

Download the [onedir ZIP](https://github.com/mimi-labs124/Skport_Signin/releases/latest/download/Skport_Signin-Windows-onedir.zip) and extract the entire archive to a permanent folder. The Windows build includes Python.

1. Open **Skport.exe**. Use **Language** in the upper right to choose **System default**, **繁體中文** or **English**. The dashboard remembers your choice.
2. Select **Install Chromium** unless the browser already shows **Installed**.
3. Endfield is enabled by default. Select **Enable** for Arknights if desired. Select **Log in** for each game, finish logging in through the browser, then confirm in the dialog.
4. Select **Check in now**. Look for **Completed** beside each game.
5. Select **Set schedule** and approve the Windows prompt. Once **Auto check-in** shows the next run, close the dashboard.

**System default** uses Traditional Chinese for Chinese Windows display languages and English for all others. To switch from Chinese, select **English** in the top-right **語言** menu. Changes take effect immediately and leave sign-in settings alone.

Prefer the command line? Run **install_skport_signin.bat** for an English setup wizard. Answer **Y** to capture your session and register the task.

> Opening the dashboard or running a manual sign-in alone does not register a task. If the next run is already shown, setup is complete.

![Example dashboard with two completed games and the next scheduled run](https://raw.githubusercontent.com/mimi-labs124/Skport_Signin/v0.6.0/docs/dashboard.en.png)

## After setup

| Situation | What to expect |
| --- | --- |
| Windows logon, noon and 20:00 | Runs use Windows local time. Daily triggers can be delayed up to 90 seconds. The Windows account that registered the task must be signed in. |
| PC asleep or turned off | Windows can catch up on a missed run when the task becomes available. |
| Failed sign-in | Windows retries up to three times, 15 minutes apart. Errors and expired sessions may trigger a desktop notification. |
| Pause or resume | Disable or enable `Skport_Signin Sign-In` in the Windows Task Scheduler Library. |

## When to return

- **Check a result** with **Refresh** or **Open logs**. For **Log in again**, sign in again for that game or run `capture_session.bat`.
- **Change games** with **Enable** or **Disable**. The task reads the same configuration on every run. Each site has an `enabled: true/false` setting and its own same-day completion state.
- **Upgrade from v0.4.x or change paths** by registering once from the new location. **Other installation or settings** indicates that the existing task points elsewhere. Registering again replaces the task with the same name.

Keep both executables and the rest of the extracted folder together. Packaged data stays in `%LOCALAPPDATA%\Skport_Signin`. Source installs use the repository folder by default. Keep settings, logs and browser profiles private. Changes to SKPORT can affect automation.

## Further reading

[Source setup, CLI and troubleshooting](https://github.com/mimi-labs124/Skport_Signin/blob/main/docs/usage.md) · [Security](./SECURITY.md) · [Changelog](https://github.com/mimi-labs124/Skport_Signin/blob/main/CHANGELOG.md) · [Contributing](https://github.com/mimi-labs124/Skport_Signin/blob/main/CONTRIBUTING.md) · [Support MimiLab on Ko-fi](https://ko-fi.com/mimilab)
