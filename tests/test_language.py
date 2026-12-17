import os
import tempfile
import time
import unittest
from string import Formatter
from unittest.mock import patch

from skport_signin.dashboard import site_status
from skport_signin.default_settings import write_default_settings
from skport_signin.language import (
    LANGUAGES,
    MESSAGES,
    load_preference,
    save_preference,
    system_language,
    translator,
)
from skport_signin.runtime import build_runtime_context


class LanguageTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.runtime = build_runtime_context(base_dir_override=tmp.name)
        self.path = self.runtime.app_paths.state_dir / "dashboard-language.txt"

    def test_windows_display_language(self):
        with (
            patch("skport_signin.language.os") as platform,
            patch("skport_signin.language.ctypes") as api,
        ):
            platform.name = "nt"
            get_id = api.windll.kernel32.GetUserDefaultUILanguage
            for lang_id in (0x0404, 0x0804, 0x0C04, 0x1004, 0x1404):
                get_id.return_value = lang_id
                self.assertEqual(system_language(), "zh-TW")
            for lang_id in (0x0409, 0x0411, 0):
                get_id.return_value = lang_id
                self.assertEqual(system_language(), "en")
            get_id.side_effect = OSError
            self.assertEqual(system_language(), "en")

    def test_language_persists_and_auto_uses_current_display_language(self):
        self.assertEqual(load_preference(self.path), "auto")
        for code in ("en", "zh-TW", "auto"):
            save_preference(self.path, code)
            with patch("skport_signin.language.system_language", return_value="en"):
                title = translator(load_preference(self.path))("title")
                self.assertEqual(title, "每日簽到" if code == "zh-TW" else "Daily check-in")
        with patch("skport_signin.language.system_language", return_value="zh-TW"):
            self.assertEqual(translator(load_preference(self.path))("title"), "每日簽到")

    def test_invalid_preference_falls_back_and_invalid_write_is_rejected(self):
        self.path.parent.mkdir()
        for contents in (b"unknown", b"\xff"):
            self.path.write_bytes(contents)
            self.assertEqual(load_preference(self.path), "auto")
        with self.assertRaises(ValueError):
            save_preference(self.path, "unknown")

    def test_placeholders_match(self):
        def fields(text):
            return {name for _, name, _, _ in Formatter().parse(text) if name}

        for key, (zh, en) in MESSAGES.items():
            self.assertTrue(zh and en, key)
            self.assertEqual(fields(zh), fields(en), key)

    def test_site_status_english(self):
        self.assertEqual(site_status(self.path, "today", translator("en")).text, "Pending")
        self.path.parent.mkdir()
        self.path.write_text('{"last_status":"SESSION_EXPIRED","last_attempt_date":"today"}')
        self.assertEqual(site_status(self.path, "today", translator("en")).text, "Log in again")

    @unittest.skipUnless(os.name == "nt", "Windows desktop integration")
    def test_switch_live_and_restore_system_without_touching_signin(self):
        import tkinter as tk

        from skport_signin.panel import Panel

        config = write_default_settings(self.runtime.app_paths)
        before = config.read_bytes()
        root = tk.Tk()
        root.withdraw()
        self.addCleanup(root.destroy)
        with (
            patch("skport_signin.language.system_language", return_value="zh-TW"),
            patch(
                "skport_signin.panel.schedule_status", return_value=("next", "12/18 12:00")
            ) as probe,
            patch("skport_signin.panel.resolve_browser_executable", return_value=__file__),
            patch("skport_signin.panel.messagebox.showerror") as error,
        ):
            panel = Panel(root, self.runtime, "auto")
            self.addCleanup(panel.pool.shutdown)
            deadline = time.monotonic() + 5
            while panel.busy and time.monotonic() < deadline:
                root.update()
                time.sleep(0.01)
            self.assertFalse(panel.busy)
            for code in ("en", "zh-TW", "en", "auto"):
                panel.language.current(LANGUAGES.index(code))
                panel.language.event_generate("<<ComboboxSelected>>")
                root.update()
                tr = translator(code)
                self.assertIn(tr("title"), root.title())
                self.assertEqual(panel.task["text"], tr("next", time="12/18 12:00"))
                self.assertEqual(panel.browser["text"], tr("installed"))
                self.assertIn(tr("login"), [b["text"] for b in panel.buttons])
                self.assertEqual(panel.notice["text"], tr("first_login"))
                self.assertEqual(load_preference(self.path), code)
                self.assertEqual(config.read_bytes(), before)
            probe.assert_called_once()
            error.assert_not_called()
