from __future__ import annotations

import pytest
import requests

from src.services.youtube_client import (
    LiveChatNotAvailableError,
    QuotaExceededError,
    YouTubeClient,
    YouTubeClientError,
    format_message_item,
)


def test_format_message_item() -> None:
    item = {
        "id": "msg1",
        "snippet": {
            "publishedAt": "2026-01-01T00:00:00Z",
            "displayMessage": "hello",
            "type": "textMessageEvent",
            "superChatDetails": {"amountDisplayString": "$5.00"},
        },
        "authorDetails": {"channelId": "ch1", "displayName": "Alice"},
    }
    msg = format_message_item(item)
    assert msg["message_id"] == "msg1"
    assert msg["author_display_name"] == "Alice"
    assert msg["super_chat_amount"] == "$5.00"


def test_get_active_live_chat_id_not_live(monkeypatch) -> None:
    monkeypatch.setenv("YOUTUBE_API_KEY", "dummy")
    client = YouTubeClient()

    def fake_request_json(url: str, params: dict) -> dict:
        return {"items": [{"liveStreamingDetails": {}}]}

    monkeypatch.setattr(client, "_request_json", fake_request_json)

    with pytest.raises(LiveChatNotAvailableError):
        client.get_active_live_chat_id("dQw4w9WgXcQ")


class _FakeResponse:
    def __init__(self, status_code: int, payload: dict, text: str = "") -> None:
        self.status_code = status_code
        self._payload = payload
        self.text = text

    def json(self) -> dict:
        return self._payload


def test_raise_api_error_quota() -> None:
    client = object.__new__(YouTubeClient)
    response = _FakeResponse(
        403,
        {
            "error": {
                "message": "quota exceeded",
                "errors": [{"reason": "quotaExceeded"}],
            }
        },
    )
    with pytest.raises(QuotaExceededError):
        client._raise_api_error(response)  # type: ignore[arg-type]


def test_request_json_network_error(monkeypatch) -> None:
    monkeypatch.setenv("YOUTUBE_API_KEY", "dummy")
    client = YouTubeClient()

    def fake_get(*args, **kwargs):
        raise requests.RequestException("network down")

    monkeypatch.setattr(requests, "get", fake_get)

    with pytest.raises(YouTubeClientError):
        client._request_json("https://example.com", {})
