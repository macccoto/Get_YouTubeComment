from __future__ import annotations

import threading
import tkinter as tk
from tkinter import filedialog, ttk

from src.services.chat_downloader import ChatDownloader
from src.services.youtube_client import YouTubeClient
from src.utils.logger import setup_logger


class App:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("YouTube Live Chat Downloader")
        self.root.geometry("800x560")

        self.logger = setup_logger()
        self.downloader: ChatDownloader | None = None
        self.worker_thread: threading.Thread | None = None

        self.url_var = tk.StringVar()
        self.output_var = tk.StringVar()
        self.format_var = tk.StringVar(value="csv")
        self.status_var = tk.StringVar(value="待機中")
        self.error_var = tk.StringVar(value="")

        self._build_ui()

    def _build_ui(self) -> None:
        frame = ttk.Frame(self.root, padding=12)
        frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(frame, text="YouTubeライブ配信URL").pack(anchor=tk.W)
        ttk.Entry(frame, textvariable=self.url_var).pack(fill=tk.X, pady=(0, 8))

        path_row = ttk.Frame(frame)
        path_row.pack(fill=tk.X, pady=(0, 8))
        ttk.Label(path_row, text="保存先").pack(side=tk.LEFT)
        ttk.Entry(path_row, textvariable=self.output_var).pack(
            side=tk.LEFT, fill=tk.X, expand=True, padx=8
        )
        ttk.Button(path_row, text="参照", command=self._choose_output_path).pack(
            side=tk.LEFT
        )

        fmt_row = ttk.Frame(frame)
        fmt_row.pack(fill=tk.X, pady=(0, 8))
        ttk.Label(fmt_row, text="保存形式").pack(side=tk.LEFT)
        ttk.Combobox(
            fmt_row,
            textvariable=self.format_var,
            values=["csv", "json"],
            state="readonly",
            width=10,
        ).pack(side=tk.LEFT, padx=8)

        btn_row = ttk.Frame(frame)
        btn_row.pack(fill=tk.X, pady=(0, 8))
        ttk.Button(btn_row, text="開始", command=self._start).pack(side=tk.LEFT)
        ttk.Button(btn_row, text="停止", command=self._stop).pack(side=tk.LEFT, padx=8)

        ttk.Label(frame, text="ステータス").pack(anchor=tk.W)
        ttk.Label(frame, textvariable=self.status_var).pack(anchor=tk.W, pady=(0, 8))

        ttk.Label(frame, text="エラー").pack(anchor=tk.W)
        ttk.Label(frame, textvariable=self.error_var, foreground="red").pack(
            anchor=tk.W, pady=(0, 8)
        )

        ttk.Label(frame, text="ログ").pack(anchor=tk.W)
        self.log_text = tk.Text(frame, height=16, state=tk.DISABLED)
        self.log_text.pack(fill=tk.BOTH, expand=True)

    def _choose_output_path(self) -> None:
        ext = self.format_var.get().lower()
        if ext not in {"csv", "json"}:
            ext = "csv"
        filetypes = [("CSV", "*.csv"), ("JSON", "*.json")]
        selected = filedialog.asksaveasfilename(
            title="保存先を選択",
            defaultextension=f".{ext}",
            filetypes=filetypes,
        )
        if selected:
            self.output_var.set(selected)

    def _start(self) -> None:
        url = self.url_var.get().strip()
        output = self.output_var.get().strip()
        fmt = self.format_var.get().strip().lower()

        if not url:
            self._set_error("URLを入力してください。")
            return
        if not output:
            self._set_error("保存先を指定してください。")
            return
        if fmt not in {"csv", "json"}:
            self._set_error("保存形式は csv または json を選択してください。")
            return

        if self.worker_thread and self.worker_thread.is_alive():
            self._set_error("すでに取得処理が実行中です。")
            return

        self.error_var.set("")
        self.status_var.set("起動準備中...")
        self._append_log("ダウンロード処理を開始します。")

        try:
            client = YouTubeClient()
        except Exception as exc:
            self._set_error(str(exc))
            return

        self.downloader = ChatDownloader(
            youtube_client=client,
            status_cb=self._set_status,
            error_cb=self._set_error,
            log_cb=self._append_log,
        )
        self.worker_thread = threading.Thread(
            target=self.downloader.run, args=(url, output, fmt), daemon=True
        )
        self.worker_thread.start()

    def _stop(self) -> None:
        if self.downloader is None:
            self._set_error("実行中の処理がありません。")
            return
        self.downloader.stop()
        self._append_log("停止要求を送信しました。")

    def _set_status(self, text: str) -> None:
        self.root.after(0, lambda: self.status_var.set(text))
        self.logger.info(text)

    def _set_error(self, text: str) -> None:
        self.root.after(0, lambda: self.error_var.set(text))
        self.logger.error(text)

    def _append_log(self, text: str) -> None:
        def _do_append() -> None:
            self.log_text.configure(state=tk.NORMAL)
            self.log_text.insert(tk.END, f"{text}\n")
            self.log_text.see(tk.END)
            self.log_text.configure(state=tk.DISABLED)

        self.root.after(0, _do_append)
        self.logger.info(text)
