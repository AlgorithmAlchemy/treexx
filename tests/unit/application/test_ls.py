# tests/unit/application/test_ls.py

import os
from collections.abc import Callable
from pathlib import Path
from types import SimpleNamespace

import pytest

from treexx.application.dto.query import ListQuery
from treexx.application.use_cases.ls import LsUseCase
from treexx.core.traversal.models import EntryType, FileEntry
from treexx.core.traversal.walker import FileWalker


def _list(query: ListQuery) -> list[FileEntry]:
    return list(LsUseCase.execute(query))


def test_ls_returns_direct_children_only(tmp_path: Path) -> None:
    (tmp_path / "notes.txt").write_text("n", encoding="utf-8")
    nested = tmp_path / "src"
    nested.mkdir()
    (nested / "main.py").write_text("m", encoding="utf-8")

    entries = _list(
        ListQuery(root=tmp_path, respect_gitignore=False),
    )

    assert {entry.relative_path.as_posix() for entry in entries} == {
        "notes.txt",
        "src",
    }


def test_ls_metadata_uses_file_size_and_hides_directory_length(
    tmp_path: Path,
) -> None:
    notes = tmp_path / "notes.txt"
    notes.write_text("abcd", encoding="utf-8")
    (tmp_path / "src").mkdir()

    entries = {
        entry.name: entry
        for entry in _list(
            ListQuery(
                root=tmp_path,
                show_hidden=True,
                respect_gitignore=False,
            )
        )
    }

    assert entries["notes.txt"].size == notes.stat().st_size
    assert entries["notes.txt"].modified_at is not None
    assert entries["notes.txt"].mode is not None
    assert len(entries["notes.txt"].mode or "") == 6
    assert entries["src"].size is None
    assert (entries["src"].mode or "").startswith("d")


@pytest.mark.parametrize(
    ("attributes", "mode"),
    [
        (0, "------"),
        (0x20, "-a----"),
        (0x01, "--r---"),
        (0x02, "---h--"),
        (0x04, "----s-"),
        (0x400, "-----l"),
        (0x10, "d-----"),
        (0x20 | 0x01 | 0x02 | 0x04 | 0x400, "-arhsl"),
    ],
)
def test_ls_mode_encodes_attribute_bits(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    attributes: int,
    mode: str,
) -> None:
    notes = tmp_path / "notes.txt"
    notes.write_text("n", encoding="utf-8")
    original = Path.stat

    def fake_stat(
        self: Path,
        follow_symlinks: bool = True,
    ) -> os.stat_result:
        info = original(self, follow_symlinks=follow_symlinks)
        if self.name != "notes.txt":
            return info
        return SimpleNamespace(  # type: ignore[return-value]
            st_mtime=info.st_mtime,
            st_size=info.st_size,
            st_file_attributes=attributes,
        )

    monkeypatch.setattr(Path, "stat", fake_stat)
    entries = _list(
        ListQuery(
            root=tmp_path,
            show_hidden=True,
            respect_gitignore=False,
        )
    )

    assert entries[0].mode == mode
    assert entries[0].size == notes.stat().st_size


def test_ls_symlink_kind_sets_the_reparse_flag(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    notes = tmp_path / "notes.txt"
    notes.write_text("abcd", encoding="utf-8")
    entry = FileEntry(
        path=notes,
        relative_path=Path("notes.txt"),
        kind=EntryType.SYMLINK,
    )
    monkeypatch.setattr(
        FileWalker,
        "list_directory",
        lambda self: iter([entry]),
    )

    listed = _list(
        ListQuery(root=tmp_path, respect_gitignore=False),
    )

    assert listed[0].mode is not None
    assert listed[0].mode.endswith("l")
    assert listed[0].size == notes.stat().st_size


def test_ls_directory_kind_has_no_length(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    notes = tmp_path / "notes.txt"
    notes.write_text("abcd", encoding="utf-8")
    entry = FileEntry(
        path=notes,
        relative_path=Path("notes.txt"),
        kind=EntryType.DIRECTORY,
    )
    monkeypatch.setattr(
        FileWalker,
        "list_directory",
        lambda self: iter([entry]),
    )

    listed = _list(
        ListQuery(root=tmp_path, respect_gitignore=False),
    )

    assert listed[0].size is None
    assert (listed[0].mode or "").startswith("d")


def test_ls_keeps_entry_when_stat_fails(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    (tmp_path / "notes.txt").write_text("n", encoding="utf-8")
    original = Path.stat

    def boom(
        self: Path,
        follow_symlinks: bool = True,
    ) -> os.stat_result:
        if self.name == "notes.txt":
            raise OSError("gone")
        return original(self, follow_symlinks=follow_symlinks)

    monkeypatch.setattr(Path, "stat", boom)
    entries = _list(
        ListQuery(
            root=tmp_path,
            show_hidden=True,
            respect_gitignore=False,
        )
    )

    assert entries[0].mode is None
    assert entries[0].size is None
    assert entries[0].name == "notes.txt"


def test_ls_hides_dot_entries_until_requested(
    tmp_path: Path,
    hide: Callable[[Path], None],
) -> None:
    secret = tmp_path / ".secret"
    secret.write_text("x", encoding="utf-8")
    hide(secret)
    (tmp_path / "notes.txt").write_text("y", encoding="utf-8")

    hidden = {
        entry.name
        for entry in _list(
            ListQuery(root=tmp_path, respect_gitignore=False),
        )
    }
    shown = {
        entry.name
        for entry in _list(
            ListQuery(
                root=tmp_path,
                show_hidden=True,
                respect_gitignore=False,
            )
        )
    }

    assert hidden == {"notes.txt"}
    assert shown == {"notes.txt", ".secret"}


def test_ls_does_not_follow_symlinks_for_size(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    target = tmp_path / "target.txt"
    target.write_text("abcd", encoding="utf-8")
    link = tmp_path / "link.txt"
    try:
        link.symlink_to(target)
    except (OSError, NotImplementedError) as exc:
        pytest.skip(f"Symbolic links are unavailable: {exc}")

    original = Path.stat

    def sized(
        self: Path,
        follow_symlinks: bool = True,
    ) -> os.stat_result:
        info = original(self, follow_symlinks=follow_symlinks)
        if self != link:
            return info
        return SimpleNamespace(  # type: ignore[return-value]
            st_mtime=info.st_mtime,
            st_size=4 if follow_symlinks else 1,
            st_file_attributes=getattr(
                info,
                "st_file_attributes",
                0,
            ),
        )

    monkeypatch.setattr(Path, "stat", sized)
    listed = _list(
        ListQuery(
            root=tmp_path,
            show_hidden=True,
            respect_gitignore=False,
        )
    )
    link_entry = next(entry for entry in listed if entry.name == "link.txt")

    assert link_entry.kind is EntryType.SYMLINK
    assert link_entry.size == 1


def test_ls_mode_has_no_bits_without_file_attributes(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    notes = tmp_path / "notes.txt"
    notes.write_text("n", encoding="utf-8")
    original = Path.stat

    def bare(
        self: Path,
        follow_symlinks: bool = True,
    ) -> os.stat_result:
        info = original(self, follow_symlinks=follow_symlinks)
        if self.name != "notes.txt":
            return info
        return SimpleNamespace(  # type: ignore[return-value]
            st_mtime=info.st_mtime,
            st_size=info.st_size,
        )

    monkeypatch.setattr(Path, "stat", bare)
    entries = _list(
        ListQuery(
            root=tmp_path,
            show_hidden=True,
            respect_gitignore=False,
        )
    )

    assert entries[0].mode == "------"
