# tests/unit/core/test_filter.py

from collections.abc import Callable
from pathlib import Path
from types import SimpleNamespace

import pytest

from treexx.core.filtering import engine as filtering_engine
from treexx.core.filtering.engine import FilterEngine


def _posix(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(filtering_engine.os, "name", "posix")


def _windows(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(filtering_engine.os, "name", "nt")


def test_dot_entries_are_hidden_on_posix(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _posix(monkeypatch)
    engine = FilterEngine(
        tmp_path,
        respect_gitignore=False,
        show_hidden=False,
    )

    assert engine.should_include(tmp_path / ".secret") is False
    assert engine.should_include(tmp_path / "visible.txt") is True


def test_show_hidden_still_applies_gitignore(tmp_path: Path) -> None:
    (tmp_path / ".gitignore").write_text(
        "secret.txt\n",
        encoding="utf-8",
    )
    engine = FilterEngine(
        tmp_path,
        respect_gitignore=True,
        show_hidden=True,
    )

    assert engine.should_include(tmp_path / "secret.txt") is False
    assert engine.should_include(tmp_path / "keep.txt") is True


def test_disabled_gitignore_keeps_visible_files(tmp_path: Path) -> None:
    (tmp_path / ".gitignore").write_text(
        "notes.txt\n",
        encoding="utf-8",
    )
    engine = FilterEngine(
        tmp_path,
        respect_gitignore=False,
        show_hidden=False,
    )

    assert engine.should_include(tmp_path / "notes.txt") is True


def test_windows_hidden_and_system_bits(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _windows(monkeypatch)
    path = tmp_path / "notes.txt"
    hidden = FilterEngine(
        tmp_path,
        respect_gitignore=False,
        show_hidden=False,
    )
    shown = FilterEngine(
        tmp_path,
        respect_gitignore=False,
        show_hidden=True,
    )

    def attributes(bits: int) -> None:
        def stat(
            self: Path,
            follow_symlinks: bool = True,
        ) -> SimpleNamespace:
            return SimpleNamespace(st_file_attributes=bits)

        monkeypatch.setattr(Path, "stat", stat)

    attributes(0)
    assert hidden.should_include(path) is True

    attributes(0x02)
    assert hidden.should_include(path) is False
    assert shown.should_include(path) is True

    attributes(0x04)
    assert hidden.should_include(path) is False
    assert shown.should_include(path) is True


def test_windows_stat_failures_are_visible(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _windows(monkeypatch)
    path = tmp_path / "notes.txt"
    engine = FilterEngine(
        tmp_path,
        respect_gitignore=False,
        show_hidden=False,
    )

    def missing_attributes(
        self: Path,
        follow_symlinks: bool = True,
    ) -> SimpleNamespace:
        return SimpleNamespace()

    monkeypatch.setattr(Path, "stat", missing_attributes)
    assert engine.should_include(path) is True

    def exploding(
        self: Path,
        follow_symlinks: bool = True,
    ) -> None:
        raise OSError("denied")

    monkeypatch.setattr(Path, "stat", exploding)
    assert engine.should_include(path) is True


def test_gitignore_is_respected_by_default(tmp_path: Path) -> None:
    (tmp_path / ".gitignore").write_text(
        "secret.txt\n",
        encoding="utf-8",
    )
    engine = FilterEngine(tmp_path, show_hidden=True)

    assert engine.should_include(tmp_path / "secret.txt") is False
    assert engine.should_include(tmp_path / "keep.txt") is True


def test_hidden_files_stay_hidden_by_default(
    tmp_path: Path,
    hide: Callable[[Path], None],
) -> None:
    secret = tmp_path / ".secret"
    secret.write_text("x", encoding="utf-8")
    hide(secret)
    engine = FilterEngine(tmp_path, respect_gitignore=False)

    assert engine.should_include(secret) is False
    assert engine.should_include(tmp_path / "keep.txt") is True


def test_should_include_treats_omitted_kind_as_a_file(
    tmp_path: Path,
) -> None:
    (tmp_path / ".gitignore").write_text(
        "logs/\n",
        encoding="utf-8",
    )
    logs = tmp_path / "logs"
    logs.mkdir()
    engine = FilterEngine(tmp_path, show_hidden=True)

    assert engine.should_include(logs) is True
    assert engine.should_include(logs, is_dir=True) is False


def test_windows_hidden_check_does_not_follow_links(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _windows(monkeypatch)
    path = tmp_path / "link"
    engine = FilterEngine(
        tmp_path,
        respect_gitignore=False,
        show_hidden=False,
    )

    def stat(
        self: Path,
        follow_symlinks: bool = True,
    ) -> SimpleNamespace:
        bits = 0x02 if follow_symlinks else 0
        return SimpleNamespace(st_file_attributes=bits)

    monkeypatch.setattr(Path, "stat", stat)

    assert engine.should_include(path) is True
