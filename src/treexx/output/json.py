# src/treexx/output/json.py

import json
from collections.abc import Iterable

from treexx.core.traversal.models import FileEntry
from treexx.output.base import OutputFormatter


class JsonFormatter(OutputFormatter):
    def render(self, entries: Iterable[FileEntry]) -> str:
        data = [_record(file_entry) for file_entry in entries]

        return json.dumps(
            data,
            ensure_ascii=False,
            indent=2,
        )


def _record(file_entry: FileEntry) -> dict[str, object]:
    record: dict[str, object] = {
        "name": file_entry.name,
        "path": file_entry.path.as_posix(),
        "relative_path": file_entry.relative_path.as_posix(),
        "type": file_entry.kind.value,
    }

    if file_entry.mode is None:
        return record

    record["mode"] = file_entry.mode
    record["length"] = file_entry.size
    if file_entry.modified_at is not None:
        record["last_write_time"] = file_entry.modified_at.isoformat(
            timespec="seconds",
        )

    return record
