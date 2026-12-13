# src/treexx/core/traversal/models.py

from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from pathlib import Path


class EntryType(StrEnum):
    FILE = "file"
    DIRECTORY = "directory"
    SYMLINK = "symlink"


@dataclass(frozen=True, slots=True)
class FileEntry:
    path: Path
    relative_path: Path
    kind: EntryType
    size: int | None = None
    modified_at: datetime | None = None
    mode: str | None = None

    @property
    def name(self) -> str:
        return self.path.name

    @property
    def is_file(self) -> bool:
        return self.kind is EntryType.FILE

    @property
    def is_dir(self) -> bool:
        return self.kind is EntryType.DIRECTORY

    @property
    def is_symlink(self) -> bool:
        return self.kind is EntryType.SYMLINK
