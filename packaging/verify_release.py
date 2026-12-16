import hashlib
import json
import os
import struct
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

root = Path(__file__).resolve().parents[1] / "dist/releases"


def main():
    if not __debug__:
        raise RuntimeError("Run verification without Python optimization.")
    for line in (root / "Skport_Signin-SHA256.txt").read_text().splitlines():
        sha, name = line.split()
        archive = root / name
        assert hashlib.sha256(archive.read_bytes()).hexdigest() == sha
        with TemporaryDirectory(prefix="簽到 check ") as tmp, ZipFile(archive) as z:
            paths = z.namelist()
            assert not [
                n
                for n in paths
                if n.startswith(
                    ("state/", "logs/", "browser-profile/", "runtime/", "config/settings.json")
                )
                or n.endswith((".sqlite", ".log", "Cookies"))
            ]
            z.extractall(tmp)
            folder = Path(tmp)
            for exe, expected in [("Skport.exe", 2), ("skport_signin.exe", 3)]:
                data = (folder / exe).read_bytes()
                # PE subsystem: 2 = Windows GUI, 3 = console.
                pe_offset = struct.unpack_from("<I", data, 0x3C)[0]
                assert struct.unpack_from("<H", data, pe_offset + 92)[0] == expected
            base = folder / "data 測試"
            env = {**os.environ, "SKPORT_SIGNIN_BASE_DIR": str(base)}

            env.pop("SKPORT_SIGNIN_CONFIG", None)

            def run(exe, *args, code=0):
                p = subprocess.run(
                    [str(folder / exe), *args], capture_output=True, env=env, timeout=45, cwd=tmp
                )
                assert p.returncode == code, (args, p.returncode, p.stderr[-500:])
                return p.stdout

            cli = "skport_signin.exe"
            run(cli, "init", "--enable-site", "arknights")
            assert json.loads(run(cli, "doctor", "--json"))["config_valid"]
            run(
                "Skport.exe",
                "--base-dir",
                str(base),
                "--config",
                str(base / "config/settings.json"),
                "run",
                "--dry-run",
            )
            assert (
                next((base / "logs").glob("*.log")).read_text(encoding="utf8").count("DRY_RUN") == 2
            )
            run("Skport.exe", "--config", str(base / "missing.json"), "run", code=30)
            print(name, sha, len(paths), "OK", flush=True)


if __name__ == "__main__":
    main()
