# Contributing to Skport_Signin

[User guide](./docs/usage.md) · [繁體中文指南](./docs/usage.zh-TW.md) · [Packaging](./docs/packaging.md) · [Release checklist](./docs/release.md)

## Develop on Windows

Use Python 3.11 or newer with Tk for the dashboard. Create the virtual environment only if you do not already have one.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\python.exe -m ruff check . Dashboard.pyw
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

To check the dashboard with a separate data directory, run the following from the repository root. An explicit `SKPORT_SIGNIN_CONFIG` environment variable still overrides the default settings path.

```powershell
.\.venv\Scripts\python.exe -m skport_signin --base-dir "$env:TEMP\skport-dev" dashboard
```

Browser testing requires Chromium. Use `doctor --install-browser` with the same environment. Registering a task with the default name replaces the existing task even when the data directory differs.

## Submit a change

- Use the issue templates. Include the Windows version, installation type, steps to reproduce and relevant redacted diagnostics. Keep [local data private](./SECURITY.md).
- Keep the dashboard, CLI and wrappers consistent. Check both source and packaged paths when changing setup or scheduling.
- Include regression tests for behavior changes. Update both READMEs, the relevant guides and the changelog for user-visible changes.
- Follow the [pull request checklist](./.github/pull_request_template.md). Keep release filenames stable.
