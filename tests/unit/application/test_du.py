# tests/unit/application/test_du.py

import os
from collections.abc import Callable
from pathlib import Path

import pytest

from treexx.application.dto.query import DiskUsageQuery
from treexx.application.use_cases.du import DiskUsageUseCase


def _usage(query: DiskUsageQuery) -> int:
    return DiskUsageUseCase.execute(query)


def test_du_execute_works_on_an_instance(tmp_path: Path) -> None:
    notes = tmp_path / "notes.txt"
    notes.write_text("ab", encoding="utf-8")

    total = DiskUsageUseCase().execute(
        DiskUsageQuery(
            root=tmp_path,
            respect_gitignore=False,
        )
    )

    assert total == notes.stat().st_size


def test_du_sums_files_and_skips_directories(tmp_path: Path) -> None:
    notes = tmp_path / "notes.txt"
    notes.write_text("abcd", encoding="utf-8")
    nested = tmp_path / "src"
    nested.mkdir()
    main = nested / "main.py"
    main.write_text("hi", encoding="utf-8")

    total = _usage(
        DiskUsageQuery(root=tmp_path, respect_gitignore=False),
    )

    assert total == notes.stat().st_size + main.stat().st_size


def test_du_of_an_empty_tree_is_zero(tmp_path: Path) -> None:
    (tmp_path / "src").mkdir()

    assert (
        _usage(
            DiskUsageQuery(
                root=tmp_path,
                respect_gitignore=False,
            )
        )
        == 0
    )


def test_du_does_not_count_symlink_targets_twice(
    tmp_path: Path,
) -> None:
    notes = tmp_path / "notes.txt"
    notes.write_text("abcd", encoding="utf-8")
    link = tmp_path / "link.txt"
    try:
        link.symlink_to(notes)
    except (OSError, NotImplementedError) as exc:
        pytest.skip(f"Symbolic links are unavailable: {exc}")

    total = _usage(
        DiskUsageQuery(
            root=tmp_path,
            respect_gitignore=False,
            show_hidden=True,
        )
    )

    assert total == notes.stat().st_size


def test_du_skips_unreadable_files(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    (tmp_path / "notes.txt").write_text("abcd", encoding="utf-8")
    original = Path.stat

    def boom(
        self: Path,
        follow_symlinks: bool = True,
    ) -> os.stat_result:
        if self.name == "notes.txt":
            raise OSError("gone")
        return original(self, follow_symlinks=follow_symlinks)

    monkeypatch.setattr(Path, "stat", boom)

    assert (
        _usage(
            DiskUsageQuery(
                root=tmp_path,
                respect_gitignore=False,
            )
        )
        == 0
    )


def test_du_keeps_summing_after_an_unreadable_file(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    blocked = tmp_path / "a.txt"
    blocked.write_text("abcd", encoding="utf-8")
    kept = tmp_path / "b.txt"
    kept.write_text("xy", encoding="utf-8")
    original = Path.stat

    def boom(
        self: Path,
        follow_symlinks: bool = True,
    ) -> os.stat_result:
        if self.name == "a.txt":
            raise OSError("gone")
        return original(self, follow_symlinks=follow_symlinks)

    monkeypatch.setattr(Path, "stat", boom)

    assert (
        _usage(
            DiskUsageQuery(
                root=tmp_path,
                respect_gitignore=False,
            )
        )
        == kept.stat().st_size
    )


def test_du_hides_dotfiles_until_requested(
    tmp_path: Path,
    hide: Callable[[Path], None],
) -> None:
    secret = tmp_path / ".secret"
    secret.write_text("abcd", encoding="utf-8")
    hide(secret)
    notes = tmp_path / "notes.txt"
    notes.write_text("xy", encoding="utf-8")
    query = DiskUsageQuery(
        root=tmp_path,
        respect_gitignore=False,
    )

    hidden = _usage(query)
    shown = _usage(
        DiskUsageQuery(
            root=tmp_path,
            respect_gitignore=False,
            show_hidden=True,
        )
    )

    assert hidden == notes.stat().st_size
    assert shown == notes.stat().st_size + secret.stat().st_size
