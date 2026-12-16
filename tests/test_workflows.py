import base64
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from skport_signin import cli
from skport_signin.commands.doctor import install_browser_runtime
from skport_signin.packaging.pyinstaller_helpers import (
    built_executable_root,
    create_release_tree,
    release_manifest,
)
from skport_signin.runtime import build_runtime_context


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.base = Path(directory.name).resolve() / "test portable"
        self.config = self.base / "config" / "settings.json"
        self.out = io.StringIO()
        self.err = io.StringIO()
        self.assertEqual(self.invoke("init", "--enable-site", "arknights"), 0)

    def invoke(self, *args):
        return cli.main(
            ["--base-dir", str(self.base), "--config", str(self.config), *args],
            stdout=self.out,
            stderr=self.err,
        )

    def read_config(self):
        return json.loads(self.config.read_text(encoding="utf-8"))

    def save_config(self, data):
        self.config.write_text(json.dumps(data), encoding="utf-8")

    def test_toggle_preserves_shared_profile_and_custom_settings(self):
        data = self.read_config()
        data["sites"][0].update(browser_profile_dir="./custom", name="My Endfield")
        data["sites"][1]["state_path"] = "./special.json"
        data["sites"].append({"key": "third", "signin_url": "https://test/third/sign-in"})
        self.save_config(data)
        self.assertEqual(self.invoke("configure-sites", "--share-arknights-profile"), 0)
        self.assertEqual(self.invoke("configure-sites", "--disable-site", "endfield"), 0)
        first, second, third = self.read_config()["sites"]
        self.assertEqual(first["name"], "My Endfield")
        self.assertFalse(first["enabled"])
        self.assertEqual(second["browser_profile_dir"], "./custom")
        self.assertEqual(second["state_path"], "./special.json")
        self.assertEqual(third, data["sites"][2])

    def test_legacy_migration_keeps_daily_state(self):
        self.save_config({"browser_profile_dir": "./legacy"})
        self.assertEqual(self.invoke("configure-sites", "--enable-site", "arknights"), 0)
        first = self.read_config()["sites"][0]
        self.assertEqual(first["state_path"], "../state/last_run.json")
        self.assertEqual(first["browser_profile_dir"], "./legacy")

    def test_no_selection_preserves_existing_config(self):
        before = self.config.read_bytes()
        with patch("builtins.input", side_effect=["n", "n"]):
            self.assertEqual(self.invoke("setup"), 30)
        self.assertEqual(self.config.read_bytes(), before)

    def test_state_file_collision_rejected_before_overwrite(self):
        for target in ["./settings.json", "../state/./endfield-last_run.json"]:
            data = self.read_config()
            data["sites"][1]["state_path"] = target
            self.save_config(data)
            self.assertEqual(self.invoke("run", "--force", "--dry-run"), 30)
            self.assertEqual(self.read_config(), data)

    def test_bad_state_does_not_block_other_site(self):
        path = self.base / "state" / "endfield-last_run.json"
        path.parent.mkdir()
        path.write_text('{"last_status":[]}', encoding="utf-8")
        self.assertEqual(self.invoke("run", "--dry-run"), 30)
        self.assertIn("[Arknights] Dry run", self.out.getvalue())
        self.assertIn("[Endfield] State file error", self.err.getvalue())

    def test_registration_passes_resolved_paths(self):
        self.config = self.base / "different settings.json"
        with patch("skport_signin.commands.register_task.shutil.which", return_value="pwsh"), \
                patch("skport_signin.commands.register_task.subprocess.run") as run:
            run.return_value.returncode = 0
            self.assertEqual(self.invoke("register-task", "--run-now"), 0)
        command = run.call_args.args[0]
        self.assertIn("-RunNow", command)
        launch = json.loads(base64.b64decode(command[command.index("-LaunchContext") + 1]))
        self.assertEqual(launch["config"], str(self.config))
        self.assertEqual(launch["base"], str(self.base))
        self.assertFalse(launch["packaged"])

    def test_install_browser_continues_on_success_only(self):
        runtime = build_runtime_context(base_dir_override=str(self.base))
        with patch("playwright.__main__.main", side_effect=SystemExit(0)):
            install_browser_runtime(runtime)
        with patch("playwright.__main__.main", side_effect=SystemExit(1)):
            with self.assertRaises(SystemExit):
                install_browser_runtime(runtime)

    def test_release_omits_runtime_data(self):
        for name in release_manifest("onedir"):
            target = self.base / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.touch()
        output = built_executable_root("onedir", self.base)
        (output / "_internal").mkdir(parents=True)
        (output / "Skport.exe").touch()
        (output / "skport_signin.exe").touch()
        (output / "state").mkdir()
        (output / "state" / "private").touch()
        release = create_release_tree("onedir", self.base)
        self.assertFalse((release / "state").exists())
        self.assertTrue((release / "_internal").is_dir())
