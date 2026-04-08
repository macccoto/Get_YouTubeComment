from __future__ import annotations

import csv
import json

from src.services.exporter import MessageExporter


def _sample_message(message_id: str = "m1") -> dict:
    return {
        "message_id": message_id,
        "published_at": "2026-01-01T00:00:00Z",
        "author_channel_id": "author1",
        "author_display_name": "Taro",
        "message_text": "こんにちは",
        "message_type": "textMessageEvent",
        "super_chat_amount": "",
        "raw_json": {"id": message_id},
    }


def test_export_csv_with_dedup(tmp_path) -> None:
    path = tmp_path / "chat.csv"
    exporter = MessageExporter(str(path), "csv")
    try:
        added1 = exporter.export_messages([_sample_message("m1"), _sample_message("m1")])
        added2 = exporter.export_messages([_sample_message("m2")])
        assert added1 == 1
        assert added2 == 1
    finally:
        exporter.close()

    with path.open("r", encoding="utf-8", newline="") as fp:
        rows = list(csv.DictReader(fp))
    assert len(rows) == 2
    assert rows[0]["message_id"] == "m1"
    assert rows[1]["message_id"] == "m2"


def test_export_json(tmp_path) -> None:
    path = tmp_path / "chat.json"
    exporter = MessageExporter(str(path), "json")
    try:
        exporter.export_messages([_sample_message("m1")])
    finally:
        exporter.close()

    payload = json.loads(path.read_text(encoding="utf-8"))
    assert len(payload) == 1
    assert payload[0]["message_id"] == "m1"
    assert payload[0]["raw_json"]["id"] == "m1"
