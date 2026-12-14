# tests/unit/output/test_tree.py

from pathlib import Path

from treexx.core.traversal.models import EntryType, FileEntry
from treexx.output.tree import TreeFormatter


def _entry(relative: str, kind: EntryType) -> FileEntry:
    path = Path(relative)
    return FileEntry(
        path=path,
        relative_path=path,
        kind=kind,
    )


def test_tree_formatter_draws_nested_branches() -> None:
    entries = [
        _entry("src", EntryType.DIRECTORY),
        _entry("src/a.py", EntryType.FILE),
        _entry("src/link", EntryType.SYMLINK),
        _entry("README", EntryType.FILE),
    ]

    output = TreeFormatter(root_name="project").render(entries)

    assert output.splitlines() == [
        "project/",
        "\u251c\u2500\u2500 src/",
        "\u2502   \u251c\u2500\u2500 a.py",
        "\u2502   \u2514\u2500\u2500 link @",
        "\u2514\u2500\u2500 README",
    ]


def test_tree_formatter_keeps_a_trailing_root_slash() -> None:
    output = TreeFormatter(root_name="project/").render([])

    assert output == "project/"


def test_tree_formatter_without_root_can_be_empty() -> None:
    assert TreeFormatter().render([]) == ""
