# tests/unit/output/test_json.py

import json
from datetime import datetime
from pathlib import Path

from treexx.core.traversal.models import EntryType, FileEntry
from treexx.output.json import JsonFormatter


def test_json_formatter_renders_an_empty_list() -> None:
    assert json.loads(JsonFormatter().render([])) == []


def test_json_formatter_keeps_unicode_names() -> None:
    name = "\u0437\u0430\u043c\u0435\u0442\u043a\u0430.txt"
    entry = FileEntry(
        path=Path(name),
        relative_path=Path(name),
        kind=EntryType.FILE,
    )

    payload = JsonFormatter().render([entry])

    assert name in payload
    assert "\\u" not in payload
    record = json.loads(payload)[0]
    assert record == {
        "name": name,
        "path": Path(name).as_posix(),
        "relative_path": name,
        "type": "file",
    }


def test_json_formatter_adds_listing_fields_when_mode_is_known() -> None:
    moment = datetime(2026, 12, 13, 21, 10, 9)
    entry = FileEntry(
        path=Path("notes.txt"),
        relative_path=Path("notes.txt"),
        kind=EntryType.FILE,
        size=4,
        mode="-a----",
        modified_at=moment,
    )

    record = json.loads(JsonFormatter().render([entry]))[0]

    assert record["mode"] == "-a----"
    assert record["length"] == 4
    assert record["last_write_time"] == "2026-12-13T21:10:09"


def test_json_formatter_omits_mtime_when_it_is_missing() -> None:
    entry = FileEntry(
        path=Path("notes.txt"),
        relative_path=Path("notes.txt"),
        kind=EntryType.FILE,
        size=4,
        mode="------",
        modified_at=None,
    )

    record = json.loads(JsonFormatter().render([entry]))[0]

    assert record["mode"] == "------"
    assert record["length"] == 4
    assert "last_write_time" not in record
