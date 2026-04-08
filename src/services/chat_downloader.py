from __future__ import annotations

import threading
from collections.abc import Callable

from src.services.exporter import MessageExporter
from src.services.youtube_client import YouTubeClient, format_message_item
from src.utils.url_parser import extract_video_id


StatusCallback = Callable[[str], None]
ErrorCallback = Callable[[str], None]
LogCallback = Callable[[str], None]


class ChatDownloader:
    def __init__(
        self,
        youtube_client: YouTubeClient,
        status_cb: StatusCallback,
        error_cb: ErrorCallback,
        log_cb: LogCallback,
    ) -> None:
        self.youtube_client = youtube_client
        self.status_cb = status_cb
        self.error_cb = error_cb
        self.log_cb = log_cb
        self.stop_event = threading.Event()

    def stop(self) -> None:
        self.stop_event.set()
        self.status_cb("停止要求を受け付けました。終了処理中...")

    def run(self, url: str, output_path: str, fmt: str) -> None:
        exporter = MessageExporter(output_path, fmt)
        page_token: str | None = None
        total_saved = 0
        self.stop_event.clear()

        try:
            video_id = extract_video_id(url)
            self.log_cb(f"videoIdを抽出: {video_id}")

            live_chat_id = self.youtube_client.get_active_live_chat_id(video_id)
            self.log_cb(f"activeLiveChatIdを取得: {live_chat_id}")
            self.status_cb("ライブチャット取得を開始しました。")

            while not self.stop_event.is_set():
                response = self.youtube_client.list_live_chat_messages(
                    live_chat_id=live_chat_id,
                    page_token=page_token,
                )
                page_token = response.get("nextPageToken")
                polling_ms = int(response.get("pollingIntervalMillis", 3000))

                items = response.get("items", [])
                formatted = [format_message_item(item) for item in items]
                added = exporter.export_messages(formatted)
                total_saved += added

                self.status_cb(f"取得中... 保存済み: {total_saved}件")
                self.log_cb(
                    f"取得件数: {len(items)}件 / 新規保存: {added}件 / 合計保存: {total_saved}件"
                )

                sleep_seconds = max(polling_ms / 1000.0, 0.5)
                self.stop_event.wait(timeout=sleep_seconds)

            self.status_cb(f"停止しました。最終保存件数: {total_saved}件")
            self.log_cb("ユーザー操作により停止しました。")
        except Exception as exc:
            self.error_cb(str(exc))
            self.status_cb("エラーで停止しました。")
            self.log_cb(f"エラー発生: {exc}")
        finally:
            exporter.close()
