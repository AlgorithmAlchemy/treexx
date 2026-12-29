from pathlib import Path

from treexx.application.dto.query import (
    DiskUsageQuery,
    FindQuery,
    ListQuery,
    TreeQuery,
)
from treexx.application.use_cases.du import DiskUsageUseCase
from treexx.application.use_cases.find import FindUseCase
from treexx.application.use_cases.ls import LsUseCase
from treexx.application.use_cases.tree import TreeUseCase
from treexx.core.traversal.models import EntryType
from treexx.core.traversal.walker import FileWalker


def _project(root: Path) -> None:
    (root / "src").mkdir()
    (root / "src" / "nested").mkdir()
    (root / "src" / "main.py").write_bytes(b"abc")
    (root / "src" / "nested" / "test.py").write_bytes(b"12345")
    (root / "readme.txt").write_bytes(b"hello")
    (root / "skip.log").write_bytes(b"ignored")
    (root / "rules.ignore").write_text(
        "rules.ignore\n*.log\n", encoding="utf-8"
    )


def test_library_tree_and_find_share_filtering(tmp_path: Path) -> None:
    _project(tmp_path)
    options = {"ignore_files": ("rules.ignore",)}
    tree = list(TreeUseCase.execute(TreeQuery(root=tmp_path, **options)))
    assert [entry.relative_path.as_posix() for entry in tree] == [
        "src",
        "src/nested",
    ]
    shallow = list(
        TreeUseCase.execute(
            TreeQuery(root=tmp_path, show_all=True, max_depth=1, **options)
        )
    )
    assert [entry.relative_path.as_posix() for entry in shallow] == [
        "src",
        "readme.txt",
    ]
    matches = list(
        FindUseCase.execute(
            FindQuery(root=tmp_path, pattern="*.PY", **options)
        )
    )
    assert [entry.relative_path.as_posix() for entry in matches] == [
        "src/nested/test.py",
        "src/main.py",
    ]
    assert all(entry.kind is EntryType.FILE for entry in matches)


def test_library_listing_and_disk_usage(tmp_path: Path) -> None:
    _project(tmp_path)
    entries = list(
        LsUseCase.execute(
            ListQuery(root=tmp_path, ignore_files=("rules.ignore",))
        )
    )
    assert [entry.name for entry in entries] == ["src", "readme.txt"]
    assert entries[0].size is None
    assert entries[1].size == 5
    assert all(entry.modified_at is not None for entry in entries)
    assert (
        DiskUsageUseCase.execute(
            DiskUsageQuery(root=tmp_path, ignore_files=("rules.ignore",))
        )
        == 13
    )


def test_library_walk_can_disable_filtering(tmp_path: Path) -> None:
    _project(tmp_path)
    entries = list(FileWalker(tmp_path, respect_gitignore=False).walk())
    assert {"skip.log", "rules.ignore"} <= {entry.name for entry in entries}
    filtered = list(
        FileWalker(tmp_path, ignore_files=("rules.ignore",)).walk()
    )
    assert not {"skip.log", "rules.ignore"} & {
        entry.name for entry in filtered
    }
