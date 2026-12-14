# tests/unit/output/test_grep.py

from pathlib import Path

from treexx.core.traversal.models import EntryType, FileEntry
from treexx.output.grep import GrepFormatter


def test_grep_formatter_prints_posix_relative_paths() -> None:
    entries = [
        FileEntry(
            path=Path("src") / "main.py",
            relative_path=Path("src") / "main.py",
            kind=EntryType.FILE,
        ),
        FileEntry(
            path=Path("README"),
            relative_path=Path("README"),
            kind=EntryType.FILE,
        ),
    ]

    assert GrepFormatter().render(entries) == "src/main.py\nREADME"


def test_grep_formatter_is_empty_without_entries() -> None:
    assert GrepFormatter().render([]) == ""
