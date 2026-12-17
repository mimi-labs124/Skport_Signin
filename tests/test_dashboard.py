import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from skport_signin.app_paths import build_app_paths
from skport_signin.daily_gate import RunGateState, mark_attempt
from skport_signin.dashboard import HIDDEN, TEAL, install, schedule_status, site_status
from skport_signin.language import translator


class DashboardTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.paths = build_app_paths(base_dir_override=temp.name)
        self.tr = translator("zh-TW")
        self.path = Path(temp.name) / "state.json"

    def test_only_current_terminal_status_counts(self):
        for status in ("SUCCESS", "ALREADY_DONE", "ERROR", "SESSION_EXPIRED", None):
            mark_attempt(self.path, RunGateState("2026-12-16", status, "2026-12-16T10:03:00"))
            title, color, complete = site_status(self.path, "2026-12-16", self.tr)
            self.assertEqual(complete, status in ("SUCCESS", "ALREADY_DONE"))
            self.assertEqual("10:03" in title, color == TEAL)
            self.assertEqual(site_status(self.path, "2026-12-17", self.tr)[0], "尚未簽到")

    def test_missing_and_invalid_state_are_distinct(self):
        self.assertEqual(site_status(self.path, "today", self.tr)[0], "尚未簽到")
        self.path.write_text("[]", encoding="utf-8")
        self.assertEqual(site_status(self.path, "today", self.tr)[0], "狀態檔異常")

    @patch("skport_signin.dashboard.subprocess.run")
    def test_schedule_distinguishes_other_installation(self, run):
        for code, label in [(2, "尚未設定"), (3, "已停用"), (4, "其他版本或設定")]:
            run.return_value = subprocess.CompletedProcess([], code)
            key, time = schedule_status(self.paths)
            self.assertEqual(self.tr(key, time=time), label)
        self.assertEqual(run.call_args.kwargs["creationflags"], HIDDEN)
        self.assertEqual(run.call_args.kwargs["env"]["CHECK_CONFIG"], str(self.paths.config_file))

    @patch("skport_signin.dashboard.subprocess.run")
    def test_browser_install_propagates_paths_and_failure(self, run):
        run.return_value = subprocess.CompletedProcess([], 20)
        self.assertEqual(install(self.paths), 20)
        command = run.call_args.args[0]
        self.assertIn(str(self.paths.config_file), command)
        self.assertIn(str(self.paths.base_dir), command)
        self.assertEqual(command[-2:], ["doctor", "--install-browser"])
