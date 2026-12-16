# -*- mode: python ; coding: utf-8 -*-

from pathlib import Path
import os

from PyInstaller.utils.hooks import collect_data_files, collect_submodules


project_root = Path(SPEC).resolve().parents[1]
build_mode = os.environ.get("SKPORT_SIGNIN_PYINSTALLER_MODE", "onedir")

datas = [
    (str(project_root / "config" / "settings.example.json"), "config"),
    (str(project_root / "register_logon_task.ps1"), "."),
]
datas += collect_data_files("playwright")
datas += collect_data_files("tzdata")

hiddenimports = collect_submodules("playwright")
hiddenimports += collect_submodules("greenlet", filter=lambda name: not name.startswith("greenlet.tests"))

a = Analysis(
    [str(project_root / "skport_signin" / "__main__.py")],
    pathex=[str(project_root)],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)
pyz = PYZ(a.pure)


standalone = build_mode == "onefile"
payload = [a.binaries, a.datas] if standalone else []
programs = [
    EXE(
        pyz, a.scripts, *payload, [],
        name=name, console=console, exclude_binaries=not standalone,
        debug=False, strip=False, upx=False, disable_windowed_traceback=True,
    )
    for name, console in (("skport_signin", True), ("Skport", False))
]
if not standalone:
    coll = COLLECT(
        *programs, a.binaries, a.datas, strip=False, upx=False, name="skport_signin",
    )
