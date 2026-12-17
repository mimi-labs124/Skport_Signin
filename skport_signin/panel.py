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

from skport_signin import __version__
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
from skport_signin.language import LANGUAGES, save_preference, translator
from skport_signin.time_helpers import load_timezone

FONT = "Microsoft JhengHei UI"


class Panel:
    def __init__(self, root, runtime, preference):
        self.root, self.runtime = root, runtime
        self.paths = runtime.app_paths
        self.config = self.paths.config_file
        self.pool = ThreadPoolExecutor(max_workers=1)
        self.busy = False
        self.preference = preference
        self.ready = False
        self.task_status = ("checking", "")
        self.last_notice = ("checking", MUTED, {})
        self.view = None
        root.configure(bg=BG)
        ttk.Style(root).theme_use("clam")
        self.build_view()
        self.check()
        root.after(60000, self.tick)

    def change_language(self, event):
        index = self.language.current()
        if index < 0 or self.busy:
            self.language.current(LANGUAGES.index(self.preference))
            return
        value = LANGUAGES[index]
        if value == self.preference:
            return
        try:
            save_preference(self.paths.state_dir / "dashboard-language.txt", value)
        except OSError as exc:
            self.language.current(LANGUAGES.index(self.preference))
            messagebox.showerror(self.tr("save_language_error"), str(exc), parent=self.root)
            return
        self.preference = value
        self.build_view()
        self.language.focus_set()

    def build_view(self):
        root = self.root
        self.tr = translator(self.preference)
        root.title(f"SKPORT  ·  {self.tr('title')}    {__version__}")
        switching = self.view is not None
        if switching:
            self.view.destroy()
        self.buttons = []
        self.view = tk.Frame(root, bg=BG)
        self.view.pack(fill="both", expand=True)
        style = ttk.Style(root)
        header = tk.Frame(self.view, bg=INK, padx=26, pady=19)
        header.pack(fill="x")
        self.label(header, "SKPORT    /    " + self.tr("title"), PAPER, 16, True).pack(side="left")
        self.language = ttk.Combobox(
            header,
            values=(self.tr("auto"), "繁體中文", "English"),
            state="readonly",
            width=15,
            font=(FONT, 10),
            takefocus=True,
        )
        self.language.current(LANGUAGES.index(self.preference))
        self.language.pack(side="right")
        self.language.bind("<<ComboboxSelected>>", self.change_language)
        self.label(header, self.tr("language"), PAPER).pack(side="right", padx=10)

        body = tk.Frame(self.view, bg=BG, padx=24, pady=18)
        body.pack(fill="both", expand=True)
        top = tk.Frame(body, bg=BG)
        top.pack(fill="x", pady=(0, 12))
        self.total = self.label(top, "", INK, 14, True)
        self.total.pack(side="left")
        self.button(top, self.tr("run"), self.run, True).pack(side="right")
        self.date = self.label(top, "")
        self.date.pack(side="left", padx=18)
        self.rows = tk.Frame(body, bg=BG)
        self.rows.pack(fill="x")
        self.browser, self.task = [
            self.setting(body, *item)
            for item in [
                (self.tr("browser"), self.tr("install"), self.bootstrap),
                (self.tr("automation"), self.tr("schedule"), self.schedule),
            ]
        ]
        self.label(body, self.tr("timing")).pack(anchor="w", pady=(8, 14))
        footer = tk.Frame(body, bg=BG)
        footer.pack(fill="x")
        self.button(footer, self.tr("refresh"), self.check).pack(side="right")
        self.button(footer, self.tr("logs"), self.logs).pack(side="right", padx=8)
        self.notice = self.label(footer, "", TEAL, 10, True)
        self.notice.configure(wraplength=310, justify="left")
        self.notice.pack(side="left")
        style.configure(
            "Horizontal.TProgressbar",
            background=TEAL,
            troughcolor="#dce7e9",
            borderwidth=0,
            thickness=6,
        )
        self.progress = ttk.Progressbar(body, mode="determinate")
        self.progress.pack(fill="x", pady=(12, 0))
        if switching:
            self.reload()
        else:
            self.refresh()
        self.display_setup()
        key, color, values = self.last_notice
        self.report(key, color, **values)
        root.update_idletasks()
        root.minsize(
            max(root.winfo_reqwidth(), int(root.winfo_fpixels("7.2i"))), root.winfo_reqheight() + 10
        )

    def report(self, key, color=TEAL, **values):
        self.last_notice = key, color, values
        self.notice.configure(text=self.tr(key, **values), fg=color)

    def display_setup(self):
        self.browser.configure(
            text=self.tr("installed" if self.ready else "missing"),
            fg=TEAL if self.ready else WARN,
        )
        key, time = self.task_status
        self.task.configure(text=self.tr(key, time=time))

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
        label.configure(width=20, anchor="w")
        label.pack(side="left")

    def setting(self, body, title, button, action):
        line = tk.Frame(body, bg=PAPER, padx=14, pady=9)
        line.pack(fill="x", pady=(8, 0))
        self.heading(line, title)
        status = self.label(line, self.tr("checking"))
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
            status = Status(self.tr("disabled"), MUTED)
            if enabled:
                status = site_status(resolve_path(self.config, site.state_path), today, self.tr)
                done += status.complete
            title = self.tr(key) if key in {"endfield", "arknights"} else site.name
            self.heading(row, title)
            self.label(row, status.text, status.color, 10, True).pack(side="left", padx=16)
            if key in {s.key for s in KNOWN_SITES}:
                self.button(
                    row,
                    self.tr("disable" if enabled else "enable"),
                    lambda k=key: self.toggle(k),
                ).pack(side="right")
            if enabled:
                self.button(row, self.tr("login"), lambda k=key: self.login(k)).pack(
                    side="right", padx=8
                )
        self.complete = done == len(self.enabled)
        self.total.configure(text=self.tr("today", done=done, total=len(self.enabled)))
        self.progress.configure(maximum=len(self.enabled), value=done)

    def tick(self):
        if not self.busy:
            self.reload()
        self.root.after(60000, self.tick)

    def reload(self):
        try:
            self.refresh()
        except Exception as exc:
            self.report("read_error", WARN, error=exc)

    def start(self, text, work, success):
        if self.busy:
            return
        self.busy = True
        for b in self.buttons:
            b.configure(state="disabled")
        self.language.configure(state="disabled")
        self.report(text, MUTED)
        self.progress.configure(mode="indeterminate")
        self.progress.start()
        future = self.pool.submit(work)

        def poll():
            if not future.done():
                self.root.after(100, poll)
                return
            self.busy = False
            self.language.configure(state="readonly")
            self.progress.stop()
            self.progress.configure(mode="determinate")
            for b in self.buttons:
                b.configure(state="normal")
            try:
                result = future.result()
                if callable(success):
                    success(result)
                elif result:
                    self.report("incomplete", WARN, code=result)
                else:
                    self.report(success)
            except Exception as exc:
                self.report("failed", WARN)
                messagebox.showerror(self.tr("failed"), str(exc), parent=self.root)
            self.reload()

        self.root.after(100, poll)

    def check(self):
        def probe():
            ready = Path(resolve_browser_executable(self.runtime)).is_file()
            try:
                task = schedule_status(self.paths)
            except (OSError, TimeoutError, subprocess.TimeoutExpired):
                task = ("task_error", "")
            return ready, task

        def display(result):
            self.ready, self.task_status = result
            self.display_setup()
            if not self.ready:
                self.report("install_first", WARN)
            else:
                self.report("complete" if self.complete else "first_login")

        self.start("probing", probe, display)

    def toggle(self, key):
        selected = self.enabled ^ {key}
        if not selected:
            self.report("keep_one", WARN)
            return
        self.start(
            "saving",
            lambda: configure_sites(
                self.config,
                runtime=self.runtime,
                enabled_sites=selected,
                share_profile_with_arknights=None,
            ),
            "saved",
        )

    def needs_browser(self):
        if not self.ready:
            self.report("install_first", WARN)
            return True
        return False

    def run(self):
        if not self.complete and self.needs_browser():
            return
        self.start(
            "running",
            lambda: run_command(runtime=self.runtime, dry_run=False, force=False),
            "complete",
        )

    def login(self, key):
        if self.needs_browser():
            return

        def confirm(_):
            saved = Event()

            def prompt():
                try:
                    messagebox.showinfo(
                        self.tr("save_login"), self.tr("confirm_login"), parent=self.root
                    )
                finally:
                    saved.set()

            self.root.after(0, prompt)
            saved.wait()
            return ""

        self.start(
            "login_wait",
            lambda: run_capture_session(runtime=self.runtime, site_name=key, confirm=confirm),
            "verify",
        )

    def bootstrap(self):
        def finished(code):
            if code:
                raise RuntimeError(self.tr("install_error"))
            self.ready = True
            self.browser.configure(text=self.tr("installed"), fg=TEAL)
            self.report("login_next")

        self.start("download", lambda: install(self.paths), finished)

    def schedule(self):
        if not messagebox.askokcancel(
            self.tr("schedule_title"),
            self.tr("confirm_schedule"),
            parent=self.root,
        ):
            return
        args = Namespace(task_name=register_task.DEFAULT_TASK_NAME, delay_seconds=90, no_pause=True)

        def finished(code):
            if code:
                raise RuntimeError(self.tr("schedule_error"))
            self.root.after_idle(self.check)

        self.start("scheduling", lambda: register_task.handle_command(args, self.runtime), finished)

    def logs(self):
        try:
            self.log_path.mkdir(parents=True, exist_ok=True)
            os.startfile(self.log_path)
        except OSError as exc:
            messagebox.showerror(self.tr("logs_error"), str(exc), parent=self.root)

    def close(self):
        if self.busy:
            self.report("wait", WARN)
            return
        self.pool.shutdown(wait=False)
        self.root.destroy()
