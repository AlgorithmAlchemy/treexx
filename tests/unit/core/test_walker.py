# tests/unit/core/test_walker.py

import os
from collections.abc import Callable
from pathlib import Path

import pytest

from treexx.core.traversal.models import EntryType
from treexx.core.traversal.walker import FileWalker


def _walk(
    root: Path,
    *,
    respect_gitignore: bool = False,
    show_hidden: bool = False,
) -> list[str]:
    return [
        entry.relative_path.as_posix()
        for entry in FileWalker(
            root=root,
            respect_gitignore=respect_gitignore,
            show_hidden=show_hidden,
        ).walk()
    ]


def test_walk_returns_directories_before_files(
    tmp_path: Path,
) -> None:
    (tmp_path / "b.txt").write_text("B", encoding="utf-8")
    (tmp_path / "a.txt").write_text("A", encoding="utf-8")
    nested = tmp_path / "nested"
    nested.mkdir()
    (nested / "c.txt").write_text("C", encoding="utf-8")

    assert _walk(tmp_path) == [
        "nested",
        "nested/c.txt",
        "a.txt",
        "b.txt",
    ]


def test_walk_sorts_directories_and_files_case_insensitively(
    tmp_path: Path,
) -> None:
    (tmp_path / "zeta").mkdir()
    (tmp_path / "Alpha").mkdir()
    (tmp_path / "z.txt").write_text("Z", encoding="utf-8")
    (tmp_path / "A.txt").write_text("A", encoding="utf-8")
    nested = tmp_path / "Alpha" / "nested"
    nested.mkdir()
    (tmp_path / "Alpha" / "b.txt").write_text("B", encoding="utf-8")
    (tmp_path / "Alpha" / "a.txt").write_text("A", encoding="utf-8")

    assert _walk(tmp_path) == [
        "Alpha",
        "Alpha/nested",
        "Alpha/a.txt",
        "Alpha/b.txt",
        "zeta",
        "A.txt",
        "z.txt",
    ]


@pytest.mark.skipif(
    os.name == "nt",
    reason="Windows cannot store two names that differ only by case",
)
def test_walk_breaks_casefold_ties_by_original_name(
    tmp_path: Path,
) -> None:
    (tmp_path / "b.txt").write_text("b", encoding="utf-8")
    if (tmp_path / "B.txt").exists():
        pytest.skip("Filesystem is case insensitive")
    (tmp_path / "B.txt").write_text("B", encoding="utf-8")

    assert _walk(tmp_path) == ["B.txt", "b.txt"]


def test_walk_returns_correct_entry_types(tmp_path: Path) -> None:
    (tmp_path / "file.txt").write_text("content", encoding="utf-8")
    (tmp_path / "directory").mkdir()
    entries = list(FileWalker(root=tmp_path, respect_gitignore=False).walk())

    assert {entry.name: entry.kind for entry in entries} == {
        "directory": EntryType.DIRECTORY,
        "file.txt": EntryType.FILE,
    }


def test_walk_does_not_follow_symbolic_links(tmp_path: Path) -> None:
    root = tmp_path / "root"
    root.mkdir()
    external = tmp_path / "external"
    external.mkdir()
    (external / "secret.txt").write_text("content", encoding="utf-8")
    link = root / "linked"
    try:
        link.symlink_to(external, target_is_directory=True)
    except (OSError, NotImplementedError) as exc:
        pytest.skip(f"Symbolic links are unavailable: {exc}")

    entries = list(FileWalker(root=root, respect_gitignore=False).walk())

    assert {entry.relative_path.as_posix() for entry in entries} == {
        "linked",
    }
    assert entries[0].kind is EntryType.SYMLINK


def test_walk_returns_empty_result_for_empty_directory(
    tmp_path: Path,
) -> None:
    assert _walk(tmp_path) == []


def test_walk_of_a_file_is_empty(tmp_path: Path) -> None:
    notes = tmp_path / "notes.txt"
    notes.write_text("n", encoding="utf-8")

    assert _walk(notes) == []


def test_walk_skips_ignored_directories_and_files(
    tmp_path: Path,
) -> None:
    (tmp_path / ".gitignore").write_text(
        "secret.txt\nskip/\n",
        encoding="utf-8",
    )
    (tmp_path / "secret.txt").write_text("x", encoding="utf-8")
    (tmp_path / "keep.txt").write_text("y", encoding="utf-8")
    skipped = tmp_path / "skip"
    skipped.mkdir()
    (skipped / "hidden.txt").write_text("z", encoding="utf-8")

    assert _walk(
        tmp_path,
        respect_gitignore=True,
        show_hidden=True,
    ) == [
        ".gitignore",
        "keep.txt",
    ]


def test_walk_hides_dot_entries_unless_requested(
    tmp_path: Path,
    hide: Callable[[Path], None],
) -> None:
    hidden_file = tmp_path / ".hidden.txt"
    hidden_file.write_text("hidden", encoding="utf-8")
    hidden = tmp_path / ".hidden"
    hidden.mkdir()
    (hidden / "secret.txt").write_text("secret", encoding="utf-8")
    (tmp_path / "visible.txt").write_text("visible", encoding="utf-8")
    hide(hidden_file)
    hide(hidden)

    assert _walk(tmp_path) == ["visible.txt"]
    assert _walk(tmp_path, show_hidden=True) == [
        ".hidden",
        ".hidden/secret.txt",
        ".hidden.txt",
        "visible.txt",
    ]


def test_list_directory_does_not_recurse(tmp_path: Path) -> None:
    (tmp_path / "notes.txt").write_text("n", encoding="utf-8")
    nested = tmp_path / "src"
    nested.mkdir()
    (nested / "main.py").write_text("m", encoding="utf-8")
    entries = FileWalker(
        root=tmp_path,
        respect_gitignore=False,
    ).list_directory()

    assert {entry.relative_path.as_posix() for entry in entries} == {
        "notes.txt",
        "src",
    }


def test_list_directory_respects_gitignore(tmp_path: Path) -> None:
    (tmp_path / ".gitignore").write_text(
        "secret.txt\n",
        encoding="utf-8",
    )
    (tmp_path / "secret.txt").write_text("x", encoding="utf-8")
    (tmp_path / "keep.txt").write_text("y", encoding="utf-8")
    names = {
        entry.name
        for entry in FileWalker(
            root=tmp_path,
            show_hidden=True,
        ).list_directory()
    }

    assert names == {".gitignore", "keep.txt"}


def test_list_directory_missing_and_file(tmp_path: Path) -> None:
    missing = tmp_path / "gone"
    walker = FileWalker(
        root=missing,
        respect_gitignore=False,
    )
    with pytest.raises(FileNotFoundError) as caught:
        list(walker.list_directory())

    assert str(caught.value) == f"Path does not exist: {walker.root}"

    notes = tmp_path / "notes.txt"
    notes.write_text("n", encoding="utf-8")
    entries = list(
        FileWalker(
            root=notes,
            respect_gitignore=False,
        ).list_directory()
    )

    assert entries[0].kind is EntryType.FILE
    assert entries[0].name == "notes.txt"


def test_list_directory_symlink(tmp_path: Path) -> None:
    target = tmp_path / "target"
    target.mkdir()
    link = tmp_path / "linked"
    try:
        link.symlink_to(target, target_is_directory=True)
    except (OSError, NotImplementedError) as exc:
        pytest.skip(f"Symbolic links are unavailable: {exc}")

    entries = list(
        FileWalker(
            root=link,
            respect_gitignore=False,
        ).list_directory()
    )

    assert len(entries) == 1
    assert entries[0].kind is EntryType.SYMLINK


def test_walker_hides_entries_by_default(
    tmp_path: Path,
    hide: Callable[[Path], None],
) -> None:
    secret = tmp_path / ".secret"
    secret.write_text("x", encoding="utf-8")
    hide(secret)
    (tmp_path / "notes.txt").write_text("y", encoding="utf-8")

    names = [entry.name for entry in FileWalker(root=tmp_path).walk()]

    assert names == ["notes.txt"]


def test_symlinks_sort_with_files(
    tmp_path: Path,
) -> None:
    directory = tmp_path / "b"
    directory.mkdir()
    (tmp_path / "c.txt").write_text("c", encoding="utf-8")
    link = tmp_path / "a"
    try:
        link.symlink_to(directory, target_is_directory=True)
    except (OSError, NotImplementedError) as exc:
        pytest.skip(f"Symbolic links are unavailable: {exc}")

    entries = list(
        FileWalker(
            root=tmp_path,
            respect_gitignore=False,
        ).walk()
    )

    assert [entry.relative_path.as_posix() for entry in entries] == [
        "b",
        "a",
        "c.txt",
    ]
    assert [entry.kind for entry in entries] == [
        EntryType.DIRECTORY,
        EntryType.SYMLINK,
        EntryType.FILE,
    ]


def test_walk_swallows_scandir_errors(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def boom(path: str) -> None:
        raise OSError("denied")

    monkeypatch.setattr(os, "scandir", boom)

    assert _walk(tmp_path) == []


def test_scan_skips_entries_that_raise(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    (tmp_path / "ok.txt").write_text("ok", encoding="utf-8")
    original_scandir = os.scandir

    class BrokenEntry:
        name = "broken"
        path = str(tmp_path / "broken")

        def is_symlink(self) -> bool:
            raise OSError("broken")

        def is_dir(self, follow_symlinks: bool = True) -> bool:
            return False

    class FakeScan:
        def __enter__(self) -> list[object]:
            with original_scandir(tmp_path) as real:
                return [BrokenEntry(), *list(real)]

        def __exit__(self, *args: object) -> None:
            return None

    monkeypatch.setattr(os, "scandir", lambda path: FakeScan())

    assert _walk(tmp_path) == ["ok.txt"]
