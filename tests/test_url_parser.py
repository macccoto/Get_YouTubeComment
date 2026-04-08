from __future__ import annotations

import pytest

from src.utils.url_parser import extract_video_id


def test_extract_video_id_from_watch_url() -> None:
    assert (
        extract_video_id("https://www.youtube.com/watch?v=dQw4w9WgXcQ")
        == "dQw4w9WgXcQ"
    )


def test_extract_video_id_from_short_url() -> None:
    assert extract_video_id("https://youtu.be/dQw4w9WgXcQ") == "dQw4w9WgXcQ"


def test_extract_video_id_from_live_url() -> None:
    assert extract_video_id("https://www.youtube.com/live/dQw4w9WgXcQ") == "dQw4w9WgXcQ"


def test_extract_video_id_invalid_url() -> None:
    with pytest.raises(ValueError):
        extract_video_id("not-a-url")


def test_extract_video_id_not_youtube() -> None:
    with pytest.raises(ValueError):
        extract_video_id("https://example.com/watch?v=dQw4w9WgXcQ")
