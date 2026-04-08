from __future__ import annotations

import os
from typing import Any

import requests
from dotenv import load_dotenv


YOUTUBE_API_BASE = "https://www.googleapis.com/youtube/v3"


class YouTubeClientError(Exception):
    """YouTube API関連エラー。"""


class ApiKeyNotFoundError(YouTubeClientError):
    """APIキー未設定エラー。"""


class LiveChatNotAvailableError(YouTubeClientError):
    """ライブチャット利用不可エラー。"""


class QuotaExceededError(YouTubeClientError):
    """クォータ超過エラー。"""


def format_message_item(item: dict[str, Any]) -> dict[str, Any]:
    """APIレスポンスから保存用データへ整形する。"""
    snippet = item.get("snippet", {})
    author = item.get("authorDetails", {})
    super_chat = snippet.get("superChatDetails", {})

    return {
        "message_id": item.get("id", ""),
        "published_at": snippet.get("publishedAt", ""),
        "author_channel_id": author.get("channelId", ""),
        "author_display_name": author.get("displayName", ""),
        "message_text": snippet.get("displayMessage", ""),
        "message_type": snippet.get("type", ""),
        "super_chat_amount": super_chat.get("amountDisplayString", ""),
        "raw_json": item,
    }


class YouTubeClient:
    def __init__(self, api_key: str | None = None, timeout: int = 15) -> None:
        load_dotenv()
        self.api_key = api_key or os.getenv("YOUTUBE_API_KEY", "")
        self.timeout = timeout
        if not self.api_key:
            raise ApiKeyNotFoundError(
                "APIキーが未設定です。.env または環境変数 YOUTUBE_API_KEY を設定してください。"
            )

    def get_active_live_chat_id(self, video_id: str) -> str:
        url = f"{YOUTUBE_API_BASE}/videos"
        params = {
            "part": "liveStreamingDetails",
            "id": video_id,
            "key": self.api_key,
        }
        data = self._request_json(url, params)
        items = data.get("items", [])
        if not items:
            raise LiveChatNotAvailableError("動画が見つかりません。")

        details = items[0].get("liveStreamingDetails", {})
        live_chat_id = details.get("activeLiveChatId")
        if not live_chat_id:
            raise LiveChatNotAvailableError(
                "配信中ではない、またはライブチャット取得不可です。"
            )
        return live_chat_id

    def list_live_chat_messages(
        self, live_chat_id: str, page_token: str | None = None
    ) -> dict[str, Any]:
        url = f"{YOUTUBE_API_BASE}/liveChat/messages"
        params = {
            "part": "id,snippet,authorDetails",
            "liveChatId": live_chat_id,
            "maxResults": 200,
            "key": self.api_key,
        }
        if page_token:
            params["pageToken"] = page_token
        return self._request_json(url, params)

    def _request_json(self, url: str, params: dict[str, Any]) -> dict[str, Any]:
        try:
            response = requests.get(url, params=params, timeout=self.timeout)
        except requests.RequestException as exc:
            raise YouTubeClientError(
                f"ネットワークエラーが発生しました: {exc}"
            ) from exc

        if response.status_code >= 400:
            self._raise_api_error(response)

        return response.json()

    def _raise_api_error(self, response: requests.Response) -> None:
        try:
            payload = response.json()
            error = payload.get("error", {})
            message = error.get("message", "APIエラーが発生しました。")
            errors = error.get("errors", [])
            reason = errors[0].get("reason", "") if errors else ""
        except ValueError:
            message = response.text
            reason = ""

        if reason in {"quotaExceeded", "dailyLimitExceeded"}:
            raise QuotaExceededError(f"クォータ制限に達しました: {message}")

        if reason in {"liveChatDisabled", "liveChatEnded"}:
            raise LiveChatNotAvailableError(
                f"ライブチャット取得不可です: {message}"
            )

        raise YouTubeClientError(f"APIエラー: {message}")
