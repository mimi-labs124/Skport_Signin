# Build Windows packages

[Developer setup](../CONTRIBUTING.md) · [Release checklist](./release.md) · [User guide](./usage.md)

Run these commands in a Windows source checkout with Python 3.11+, Tk and the development dependencies installed. Use the repository root as the working directory. The build scripts use `python` by default. Pass `-Python .\.venv\Scripts\python.exe` to select the project environment.

## Build both release archives

```powershell
powershell -ExecutionPolicy Bypass -File .\packaging\package_release.ps1 -Python .\.venv\Scripts\python.exe
.\.venv\Scripts\python.exe packaging\verify_release.py
```

The release script builds both formats, stages the files listed in [the release manifest](../skport_signin/packaging/pyinstaller_helpers.py) and writes two ZIPs and a SHA-256 file in `dist/releases/`. Use `-SkipBuild` only if the existing outputs match the source you intend to publish.

| Format | Build output | Runtime behavior |
| --- | --- | --- |
| onedir | `dist/pyinstaller/onedir/skport_signin/` | Both executables share the adjacent `_internal` directory. |
| onefile | `dist/pyinstaller/onefile/` | Each executable extracts its runtime on launch. |

Both formats include the windowless `Skport.exe` and the console `skport_signin.exe`. The dashboard uses the CLI for browser installation. Neither build includes Chromium. See [data locations and browser setup](./usage.md).

## Build one format during development

Choose the command for the format you want. These commands build the executables only.

```powershell
.\.venv\Scripts\python.exe -m skport_signin package onedir
.\.venv\Scripts\python.exe -m skport_signin package onefile
```

The PowerShell wrappers [build_onedir.ps1](../packaging/build_onedir.ps1) and [build_onefile.ps1](../packaging/build_onefile.ps1) also install the development dependencies. Both use the same [PyInstaller spec](../packaging/skport_signin.spec).

## What verification covers

GitHub Actions builds the Windows onedir package and checks that the CLI responds to `--help`. The [local verifier](../packaging/verify_release.py) checks the archives listed in the local checksum file, rejects common private files, verifies Windows executable types and runs isolated two-game dry runs. It also checks that the background process returns code 30 for a missing configuration. These checks do not sign in to SKPORT or register a Windows task.
