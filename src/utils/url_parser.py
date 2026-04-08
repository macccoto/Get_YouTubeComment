from __future__ import annotations

import re
from urllib.parse import parse_qs, urlparse


VIDEO_ID_PATTERN = re.compile(r"^[a-zA-Z0-9_-]{11}$")


def extract_video_id(url: str) -> str:
    """YouTube URLからvideoIdを抽出する。"""
    if not url or not url.strip():
        raise ValueError("URLが空です。")

    target = url.strip()
    parsed = urlparse(target)

    if parsed.scheme not in {"http", "https"}:
        raise ValueError("無効なURLです。http/httpsで始めてください。")

    host = parsed.netloc.lower()
    if host.startswith("www."):
        host = host[4:]

    video_id = ""

    if host == "youtu.be":
        video_id = parsed.path.lstrip("/").split("/")[0]
    elif host in {"youtube.com", "m.youtube.com"}:
        if parsed.path == "/watch":
            qs = parse_qs(parsed.query)
            video_id = qs.get("v", [""])[0]
        elif parsed.path.startswith("/live/"):
            video_id = parsed.path.split("/live/")[1].split("/")[0]
        elif parsed.path.startswith("/shorts/"):
            video_id = parsed.path.split("/shorts/")[1].split("/")[0]
    else:
        raise ValueError("YouTube URLではありません。")

    if not VIDEO_ID_PATTERN.match(video_id):
        raise ValueError("videoIdを抽出できませんでした。")

    return video_id
