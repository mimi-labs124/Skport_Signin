from __future__ import annotations

import os
import subprocess
import tkinter as tk
from argparse import Namespace
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
from threading import Event
from tkinter import messagebox, ttk

from skport_signin.commands import register_task
from skport_signin.commands.capture_session import run_capture_session
from skport_signin.commands.configure_sites import configure_sites
from skport_signin.commands.doctor import resolve_browser_executable
from skport_signin.commands.run import run_command
from skport_signin.config import load_runtime_settings, resolve_path
from skport_signin.dashboard import (
    BG,
    INK,
    MUTED,
    PAPER,
    TEAL,
    TINT,
    WARN,
    Status,
    install,
    schedule_status,
    site_status,
)
from skport_signin.default_settings import DEFAULT_SIGNIN_URL, KNOWN_SITES
from skport_signin.time_helpers import load_timezone

FONT = "Microsoft JhengHei UI"


class Panel:
    def __init__(self, root, runtime):
        self.root, self.runtime = root, runtime
        self.paths = runtime.app_paths
        self.config = self.paths.config_file
        self.pool = ThreadPoolExecutor(max_workers=1)
        self.busy = False
        self.buttons = []
        root.configure(bg=BG)
        header = tk.Frame(root, bg=INK, padx=26, pady=19)
        header.pack(fill="x")
        self.label(header, "SKPORT    /    每日簽到", PAPER, 16, True).pack(side="left")
        self.date = self.label(header, "", "#a4e4d8")
        self.date.pack(side="right")
        body = tk.Frame(root, bg=BG, padx=24, pady=18)
        body.pack(fill="both", expand=True)
        top = tk.Frame(body, bg=BG)
        top.pack(fill="x", pady=(0, 12))
        self.total = self.label(top, "", INK, 14, True)
        self.total.pack(side="left")
        self.button(top, "立即簽到", self.run, True).pack(side="right")
        self.rows = tk.Frame(body, bg=BG)
        self.rows.pack(fill="x")
        self.browser, self.task = [
            self.setting(body, *item)
            for item in [
                ("瀏覽器", "安裝 Chromium", self.bootstrap),
                ("自動簽到", "設定排程", self.schedule),
            ]
        ]
        self.label(body, "預設於 Windows 登入時及每日 12:00、20:00 執行，延遲最多 90 秒。").pack(
            anchor="w", pady=(8, 14)
        )
        footer = tk.Frame(body, bg=BG)
        footer.pack(fill="x")
        self.button(footer, "更新狀態", self.check).pack(side="right")
        self.button(footer, "開啟紀錄", self.logs).pack(side="right", padx=8)
        self.notice = self.label(footer, "", TEAL, 10, True)
        self.notice.configure(wraplength=310, justify="left")
        self.notice.pack(side="left")
        style = ttk.Style(root)
        style.theme_use("clam")
        style.configure(
            "Horizontal.TProgressbar",
            background=TEAL,
            troughcolor="#dce7e9",
            borderwidth=0,
            thickness=6,
        )
        self.progress = ttk.Progressbar(body, mode="indeterminate")
        self.progress.pack(fill="x", pady=(12, 0))
        self.refresh()
        root.update_idletasks()
        root.minsize(
            max(root.winfo_reqwidth(), int(root.winfo_fpixels("6.6i"))), root.winfo_reqheight() + 10
        )
        self.check()
        root.after(60000, self.tick)

    def label(self, parent, text, color=MUTED, size=10, bold=False):
        return tk.Label(
            parent,
            text=text,
            bg=parent["bg"],
            fg=color,
            font=(FONT, size, "bold" if bold else "normal"),
        )

    def button(self, parent, text, action, primary=False):
        b = tk.Button(
            parent,
            text=text,
            command=action,
            font=(FONT, 10, "bold"),
            bg=TEAL if primary else TINT,
            fg=PAPER if primary else TEAL,
            activebackground="#b4ded6",
            activeforeground=INK,
            cursor="hand2",
            relief="flat",
            padx=14,
            pady=7,
            bd=0,
        )
        self.buttons.append(b)
        return b

    def heading(self, parent, title):
        label = self.label(parent, title, INK, 11, True)
        label.configure(width=16, anchor="w")
        label.pack(side="left")

    def setting(self, body, title, button, action):
        line = tk.Frame(body, bg=PAPER, padx=14, pady=9)
        line.pack(fill="x", pady=(8, 0))
        self.heading(line, title)
        status = self.label(line, "檢查中…")
        status.pack(side="left", padx=18)
        self.button(line, button, action).pack(side="right")
        return status

    def refresh(self):
        settings = load_runtime_settings(self.config, DEFAULT_SIGNIN_URL)
        self.log_path = resolve_path(self.config, settings.log_dir)
        today = datetime.now(load_timezone(settings.timezone)).date().isoformat()
        self.date.configure(text=f"{today}    {settings.timezone}")
        sites = {s.key: s for s in settings.sites}
        self.enabled = {s.key for s in settings.sites if s.enabled}
        for child in self.rows.winfo_children():
            child.destroy()
        self.buttons = [b for b in self.buttons if b.winfo_exists()]
        done = 0
        for key, site in {**{s.key: s for s in KNOWN_SITES}, **sites}.items():
            row = tk.Frame(self.rows, bg=PAPER, padx=14, pady=12)
            row.pack(fill="x", pady=(0, 2))
            enabled = key in self.enabled
            status = Status("已停用", MUTED)
            if enabled:
                status = site_status(resolve_path(self.config, site.state_path), today)
                done += status.complete
            title = {"endfield": "明日方舟：終末地", "arknights": "明日方舟"}.get(key, site.name)
            self.heading(row, title)
            self.label(row, status.text, status.color, 10, True).pack(side="left", padx=16)
            if key in {s.key for s in KNOWN_SITES}:
                self.button(row, "停用" if enabled else "啟用", lambda k=key: self.toggle(k)).pack(
                    side="right"
                )
            if enabled:
                self.button(row, "登入", lambda k=key: self.login(k)).pack(side="right", padx=8)
        self.complete = done == len(self.enabled)
        self.total.configure(text=f"今日完成    {done} / {len(self.enabled)}")
        self.progress.configure(maximum=len(self.enabled), value=done)

    def tick(self):
        if not self.busy:
            self.reload()
        self.root.after(60000, self.tick)

    def reload(self):
        try:
            self.refresh()
        except Exception as exc:
            self.notice.configure(text=f"讀取失敗  {exc}", fg=WARN)

    def start(self, text, work, success):
        if self.busy:
            return
        self.busy = True
        for b in self.buttons:
            b.configure(state="disabled")
        self.notice.configure(text=text, fg=MUTED)
        self.progress.configure(mode="indeterminate")
        self.progress.start()
        future = self.pool.submit(work)

        def poll():
            if not future.done():
                self.root.after(100, poll)
                return
            self.busy = False
            self.progress.stop()
            self.progress.configure(mode="determinate")
            for b in self.buttons:
                b.configure(state="normal")
            try:
                result = future.result()
                if callable(success):
                    success(result)
                elif result:
                    self.notice.configure(text=f"操作未完成（{result}），請檢查設定或紀錄", fg=WARN)
                else:
                    self.notice.configure(text=success, fg=TEAL)
            except Exception as exc:
                self.notice.configure(text="操作失敗", fg=WARN)
                messagebox.showerror("操作失敗", str(exc), parent=self.root)
            self.reload()

        self.root.after(100, poll)

    def check(self):
        def probe():
            ready = Path(resolve_browser_executable(self.runtime)).is_file()
            try:
                task = schedule_status(self.paths)
            except (OSError, TimeoutError, subprocess.TimeoutExpired):
                task = "無法讀取排程"
            return ready, task

        def display(result):
            ready, task = result
            self.browser.configure(
                text="已安裝" if ready else "尚未安裝", fg=TEAL if ready else WARN
            )
            self.task.configure(text=task)
            self.ready = ready
            self.notice.configure(
                text=("今日簽到已完成" if self.complete else "首次使用請先登入各站")
                if ready
                else "請先安裝 Chromium"
            )

        self.start("正在檢查環境…", probe, display)

    def toggle(self, key):
        selected = self.enabled ^ {key}
        if not selected:
            self.notice.configure(text="請至少保留一個啟用的站點", fg=WARN)
            return
        self.start(
            "儲存中…",
            lambda: configure_sites(
                self.config,
                runtime=self.runtime,
                enabled_sites=selected,
                share_profile_with_arknights=None,
            ),
            "站點設定已儲存",
        )

    def needs_browser(self):
        if not getattr(self, "ready", False):
            self.notice.configure(text="請先按「安裝 Chromium」", fg=WARN)
            return True
        return False

    def run(self):
        if not self.complete and self.needs_browser():
            return
        self.start(
            "正在簽到…",
            lambda: run_command(runtime=self.runtime, dry_run=False, force=False),
            "檢查完成，今日已簽到",
        )

    def login(self, key):
        if self.needs_browser():
            return

        def confirm(_):
            saved = Event()

            def prompt():
                try:
                    messagebox.showinfo(
                        "儲存登入", "請在瀏覽器完成登入，再按確定關閉瀏覽器。", parent=self.root
                    )
                finally:
                    saved.set()

            self.root.after(0, prompt)
            saved.wait()
            return ""

        self.start(
            "請在瀏覽器登入…",
            lambda: run_capture_session(runtime=self.runtime, site_name=key, confirm=confirm),
            "已關閉瀏覽器，請按立即簽到驗證",
        )

    def bootstrap(self):
        def finished(code):
            if code:
                raise RuntimeError("安裝失敗，請檢查網路連線和磁碟空間。")
            self.ready = True
            self.browser.configure(text="已安裝", fg=TEAL)
            self.notice.configure(text="安裝完成，請登入", fg=TEAL)

        self.start("正在下載 Chromium…", lambda: install(self.paths), finished)

    def schedule(self):
        if not messagebox.askokcancel(
            "設定自動簽到",
            "將建立或取代同名排程，使用目前的設定與程式位置。\n請在 Windows 權限提示中按「是」。",
            parent=self.root,
        ):
            return
        args = Namespace(task_name=register_task.DEFAULT_TASK_NAME, delay_seconds=90, no_pause=True)

        def finished(code):
            if code:
                raise RuntimeError("排程未更新，請確認系統管理員權限。")
            self.root.after_idle(self.check)

        self.start(
            "正在設定排程…", lambda: register_task.handle_command(args, self.runtime), finished
        )

    def logs(self):
        try:
            self.log_path.mkdir(parents=True, exist_ok=True)
            os.startfile(self.log_path)
        except OSError as exc:
            messagebox.showerror("無法開啟紀錄", str(exc), parent=self.root)

    def close(self):
        if self.busy:
            self.notice.configure(text="請等待目前操作完成再關閉", fg=WARN)
            return
        self.pool.shutdown(wait=False)
        self.root.destroy()
