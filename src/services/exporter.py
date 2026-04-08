from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any


FIELDS = [
    "message_id",
    "published_at",
    "author_channel_id",
    "author_display_name",
    "message_text",
    "message_type",
    "super_chat_amount",
    "raw_json",
]


class MessageExporter:
    def __init__(self, output_path: str, fmt: str) -> None:
        self.output_path = Path(output_path)
        self.format = fmt.lower()
        self.seen_message_ids: set[str] = set()
        self._csv_file = None
        self._csv_writer = None
        self._json_records: list[dict[str, Any]] = []

        self.output_path.parent.mkdir(parents=True, exist_ok=True)
        if self.format not in {"csv", "json"}:
            raise ValueError("保存形式は csv または json を指定してください。")

        if self.format == "csv":
            self._open_csv()

    def _open_csv(self) -> None:
        self._csv_file = self.output_path.open("w", newline="", encoding="utf-8")
        self._csv_writer = csv.DictWriter(self._csv_file, fieldnames=FIELDS)
        self._csv_writer.writeheader()

    def export_messages(self, messages: list[dict[str, Any]]) -> int:
        added = 0
        for message in messages:
            message_id = message.get("message_id", "")
            if not message_id or message_id in self.seen_message_ids:
                continue

            self.seen_message_ids.add(message_id)
            row = {key: message.get(key, "") for key in FIELDS}
            row["raw_json"] = json.dumps(message.get("raw_json", {}), ensure_ascii=False)

            if self.format == "csv":
                self._csv_writer.writerow(row)
            else:
                raw = message.get("raw_json", {})
                self._json_records.append(
                    {
                        **row,
                        "raw_json": raw,
                    }
                )
            added += 1

        if self.format == "csv" and self._csv_file:
            self._csv_file.flush()

        return added

    def close(self) -> None:
        if self._csv_file:
            self._csv_file.close()
            self._csv_file = None
            self._csv_writer = None

        if self.format == "json":
            with self.output_path.open("w", encoding="utf-8") as fp:
                json.dump(self._json_records, fp, ensure_ascii=False, indent=2)
