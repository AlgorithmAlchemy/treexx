# tests/unit/core/test_models.py

from dataclasses import FrozenInstanceError
from pathlib import Path

import pytest

from treexx.core.traversal.models import EntryType, FileEntry


def test_file_entry_name_comes_from_the_path(tmp_path: Path) -> None:
    entry = FileEntry(
        path=tmp_path / "notes.txt",
        relative_path=Path("notes.txt"),
        kind=EntryType.FILE,
    )

    assert entry.name == "notes.txt"


@pytest.mark.parametrize(
    ("kind", "is_file", "is_dir", "is_symlink"),
    [
        (EntryType.FILE, True, False, False),
        (EntryType.DIRECTORY, False, True, False),
        (EntryType.SYMLINK, False, False, True),
    ],
)
def test_file_entry_kind_flags_are_exclusive(
    tmp_path: Path,
    kind: EntryType,
    is_file: bool,
    is_dir: bool,
    is_symlink: bool,
) -> None:
    entry = FileEntry(
        path=tmp_path / "entry",
        relative_path=Path("entry"),
        kind=kind,
    )

    assert entry.is_file is is_file
    assert entry.is_dir is is_dir
    assert entry.is_symlink is is_symlink


def test_entry_type_values_match_the_public_names() -> None:
    assert EntryType.FILE == "file"
    assert EntryType.DIRECTORY == "directory"
    assert EntryType.SYMLINK == "symlink"


def test_file_entry_starts_empty_and_rejects_changes(
    tmp_path: Path,
) -> None:
    entry = FileEntry(
        path=tmp_path / "notes.txt",
        relative_path=Path("notes.txt"),
        kind=EntryType.FILE,
    )

    assert entry.size is None
    assert entry.modified_at is None
    assert entry.mode is None
    with pytest.raises(FrozenInstanceError):
        entry.size = 1  # type: ignore[misc]
    assert not hasattr(entry, "__dict__")
