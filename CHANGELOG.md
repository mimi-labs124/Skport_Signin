# Changelog

All notable changes to Skport_Signin will be documented in this file.

The format is based on Keep a Changelog and uses a simple `major.minor.patch` versioning scheme.


## [Unreleased]

## [0.6.0] - 2026-12-17

- Added English dashboard labels, sign-in and schedule status messages, prompts and error guidance.
- Follow the Windows display language on startup or choose English or Traditional Chinese in the dashboard.
- Remember manual language choices separately from site settings and scheduled runs.
- Updated both quick starts with new dashboard screenshots.

## [0.5.0] - 2026-12-16

- Added a Traditional Chinese dashboard for status, browser installation, login, site selection, sign-in and scheduling.
- Added a windowless Windows entry point alongside the CLI. Re-register older tasks to use it.
- Preserved custom configuration during setup and isolated invalid site state files.
- Improved retry handling for incomplete attendance pages and added evening schedule recovery.
- Added release checks for both executable entry points and excluded local runtime data.

## [0.4.4] - 2026-11-09

### Changed

- Added a daily scheduled task trigger (`-Daily -At 12:00PM`) and `-StartWhenAvailable` alongside `-AtLogOn` in `register_logon_task.ps1` so machines that stay awake or wake from sleep still run daily sign-ins and recover missed triggers
- Added Python 3.13, read-only permissions, and concurrency cancellation to the GitHub Actions CI workflow

### Fixed

- Stopped treating a logged-out Endfield attendance calendar as `ALREADY_DONE`. A logged-out session still receives a full calendar with nothing claimable, which silently gated the day and skipped the reward; it now reports `SESSION_EXPIRED` (uses `hasToday`, or at least one claimed day when `hasToday` is absent)
- Caught and retried browser context launch failures in shared-profile runs so every affected site records `ERROR`, logs the failure, and sends a Windows notification instead of aborting the run
- Ensured `capture-session` always closes its persistent browser context in a `finally` block so interrupted captures do not leave the profile locked
- Retried transient per-site `ERROR` results once before recording the daily outcome
- Replaced hardcoded `UNKNOWN` strings and stale `updated_at` timestamps in the run command

## [0.4.3] - 2026-04-11

### Fixed

- Added Windows notifications for general sign-in failures, so failed runs no longer stay silent when the result is `ERROR`
- Expanded sign-in log entries with per-site start markers and resolved site details to make scheduled-run failures easier to diagnose
- Included exception type names and final page URLs in more failure messages to improve troubleshooting from logs alone

## [0.4.2] - 2026-04-10

### Fixed

- Changed `capture-session` without `--site` to capture every currently enabled site, so `capture_session.bat` follows the selected site configuration instead of only refreshing Endfield

## [0.4.1] - 2026-04-09

### Fixed

- Prevented hidden `pythonw.exe` scheduled runs from aborting when no console `stdout` or `stderr` stream is attached
- Updated the Windows logon task launcher to prefer `.venv\Scripts\python.exe` before `.venv\Scripts\pythonw.exe`, reducing silent background-run failures in source mode
- Added regression coverage for missing-console scheduled runs and for the scheduled task launcher order

## [0.4.0] - 2026-04-03

### Added

- Added `skport_signin setup --interactive` as the official guided setup flow inside the unified CLI
- Expanded `doctor` into a real health check that reports config validity, enabled sites, per-site resolved paths, and writable runtime directories

### Changed

- Simplified `install_skport_signin.bat` so it now acts as a Windows launcher that bootstraps Python and hands off to `skport_signin setup --interactive`
- Moved config and daily state persistence to atomic file replacement to reduce the chance of half-written JSON files
- Tightened logged-out detection so generic page copy is less likely to be misclassified as `SESSION_EXPIRED`

## [0.3.1] - 2026-04-03

### Fixed

- Removed UTF-8 BOM from `pyproject.toml` and Windows batch wrappers so CI and `cmd.exe` no longer fail on parse
- Fixed guided installer argument assembly so enabled sites are not passed as both enabled and disabled
- Hardened Windows installer wrappers to detect broken `.venv` interpreters and rebuild them automatically
- Added Python launcher fallback discovery for Windows installs where `py` or `python` is not available on `PATH`

## [0.3.0] - 2026-04-03

### Added

- Catalog-driven known-site configuration that writes both `endfield` and `arknights` into config with per-site `enabled` flags
- Generic `configure-sites` CLI flags for enabling/disabling known sites instead of a hardcoded Arknights toggle
- Release checksum output (`Skport_Signin-SHA256.txt`) alongside Windows release archives

### Changed

- Simplified the daily gate to same-day completion tracking only; retry counting was removed from new state files and active config
- Updated guided setup to ask which sites to enable and whether Arknights should share the Endfield profile only when both are enabled
- Refreshed `settings.example.json`, README docs, and release guidance for the enabled/disabled site model
- Bumped package and release metadata from `0.2.0` to `0.3.0`

## [0.2.0] - 2026-04-03

### Added

- Python package metadata with `skport_signin` console entry point
- Unified CLI with `run`, `capture-session`, `configure-sites`, `register-task`, `doctor`, `paths`, `package onedir`, and `package onefile`
- Centralized source-mode vs packaged-mode path resolution
- Config initialization and doctor commands
- PyInstaller build helpers and Windows packaging scripts
- Release and packaging documentation
- Additional tests for paths, CLI, doctor, packaging, and release docs

### Changed

- Moved core runtime behavior behind package command modules
- Converted root Python entry scripts into thin legacy shims
- Updated batch wrappers to prefer `skport_signin.exe` and otherwise call `python -m skport_signin`
- Updated task registration to schedule the unified CLI run path
- Improved repo documentation for source mode, packaged mode, and sensitive data handling
