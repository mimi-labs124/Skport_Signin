"""Dashboard language and per-installation preferences. No Tk dependency."""

from __future__ import annotations

import ctypes
import os
from pathlib import Path

from skport_signin.file_io import write_text_atomic

LANGUAGES = ("auto", "zh-TW", "en")


def system_language() -> str:
    """Use the Windows user's UI language, independent of region and date formats."""
    if os.name == "nt":
        try:
            # LANGID's low ten bits identify the primary language (0x04 = Chinese).
            if ctypes.windll.kernel32.GetUserDefaultUILanguage() & 0x3FF == 0x04:
                return "zh-TW"
        except (AttributeError, OSError):
            pass
    return "en"


def load_preference(path: Path) -> str:
    try:
        value = path.read_text(encoding="utf-8").strip()
    except (OSError, UnicodeError):
        return "auto"
    return value if value in LANGUAGES else "auto"


def save_preference(path: Path, value: str) -> None:
    if value not in LANGUAGES:
        raise ValueError(value)
    path.parent.mkdir(parents=True, exist_ok=True)
    write_text_atomic(path, value + "\n")


def translator(preference: str):
    language = system_language() if preference == "auto" else preference
    column = 0 if language == "zh-TW" else 1

    def translate(key: str, **values) -> str:
        return MESSAGES[key][column].format(**values)

    return translate


MESSAGES = {
    "title": ("每日簽到", "Daily check-in"),
    "language": ("語言", "Language"),
    "auto": ("跟隨系統", "System default"),
    "save_language_error": ("無法儲存語言偏好", "Could not save language preference"),
    "load_error": ("無法載入設定", "Could not load settings"),
    "run": ("立即簽到", "Check in now"),
    "browser": ("瀏覽器", "Browser"),
    "install": ("安裝 Chromium", "Install Chromium"),
    "automation": ("自動簽到", "Auto check-in"),
    "schedule": ("設定排程", "Set schedule"),
    "timing": (
        "預設於 Windows 登入時及每日 12:00、20:00 執行，延遲最多 90 秒。",
        "Runs at Windows sign-in, 12:00 and 20:00 local time. Allow up to 90 seconds.",
    ),
    "refresh": ("更新狀態", "Refresh"),
    "logs": ("開啟紀錄", "Open logs"),
    "checking": ("檢查中…", "Checking…"),
    "disabled": ("已停用", "Disabled"),
    "endfield": ("明日方舟：終末地", "Arknights: Endfield"),
    "arknights": ("明日方舟", "Arknights"),
    "enable": ("啟用", "Enable"),
    "disable": ("停用", "Disable"),
    "login": ("登入", "Log in"),
    "today": ("今日完成    {done} / {total}", "Completed today    {done} / {total}"),
    "read_error": ("讀取失敗  {error}", "Could not read settings. {error}"),
    "incomplete": (
        "操作未完成（{code}），請檢查設定或紀錄",
        "Check settings or logs (code {code}).",
    ),
    "failed": ("操作失敗", "Action failed"),
    "task_error": ("無法讀取排程", "Schedule unavailable"),
    "installed": ("已安裝", "Installed"),
    "missing": ("尚未安裝", "Not installed"),
    "complete": ("今日簽到已完成", "All done for today"),
    "first_login": ("首次使用請先登入各站", "Log in to each game before first use."),
    "install_first": ("請先安裝 Chromium", "Install Chromium first."),
    "probing": ("正在檢查環境…", "Checking setup…"),
    "keep_one": ("請至少保留一個啟用的站點", "Keep at least one game enabled."),
    "saving": ("儲存中…", "Saving…"),
    "saved": ("站點設定已儲存", "Game settings saved"),
    "running": ("正在簽到…", "Checking in…"),
    "save_login": ("儲存登入", "Save session"),
    "confirm_login": (
        "請在瀏覽器完成登入，再按確定關閉瀏覽器。",
        "Finish logging in in the browser, then select OK to close it.",
    ),
    "login_wait": ("請在瀏覽器登入…", "Log in through the browser…"),
    "verify": ("已關閉瀏覽器，請按立即簽到驗證", "Select Check in now to verify your login."),
    "install_error": (
        "安裝失敗，請檢查網路連線和磁碟空間。",
        "Installation failed. Check your connection and available disk space.",
    ),
    "login_next": ("安裝完成，請登入", "Installed. Log in to continue."),
    "download": ("正在下載 Chromium…", "Downloading Chromium…"),
    "schedule_title": ("設定自動簽到", "Set up automatic check-in"),
    "confirm_schedule": (
        "將建立或取代同名排程，使用目前的設定與程式位置。\n請在 Windows 權限提示中按「是」。",
        "Create or replace the task using this installation and its settings?\n"
        "Select Yes when Windows asks for permission.",
    ),
    "schedule_error": (
        "排程未更新，請確認系統管理員權限。",
        "The schedule was not updated. Check administrator permissions.",
    ),
    "scheduling": ("正在設定排程…", "Setting up the schedule…"),
    "logs_error": ("無法開啟紀錄", "Could not open logs"),
    "wait": ("請等待目前操作完成再關閉", "Wait for this action to finish before closing."),
    "bad_state": ("狀態檔異常", "Invalid state file"),
    "pending": ("尚未簽到", "Pending"),
    "expired": ("請重新登入", "Log in again"),
    "retry": ("待重試", "Retry needed"),
    "done": ("已完成", "Completed"),
    "unregistered": ("尚未設定", "Not scheduled"),
    "other": ("其他版本或設定", "Other installation or settings"),
    "next": ("下次  {time}", "Next  {time}"),
}
