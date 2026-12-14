# tests/unit/application/test_find.py

from collections.abc import Callable
from pathlib import Path

from treexx.application.dto.query import FindQuery
from treexx.application.use_cases.find import FindUseCase


def _names(query: FindQuery) -> set[str]:
    return {entry.name for entry in FindUseCase.execute(query)}


def test_find_star_matches_every_name(tmp_path: Path) -> None:
    (tmp_path / "notes.txt").write_text("n", encoding="utf-8")
    (tmp_path / "src").mkdir()

    assert _names(
        FindQuery(
            root=tmp_path,
            pattern="*",
            respect_gitignore=False,
        )
    ) == {"notes.txt", "src"}


def test_find_matches_names_without_case(
    tmp_path: Path,
) -> None:
    (tmp_path / "README.MD").write_text("a", encoding="utf-8")
    (tmp_path / "notes.txt").write_text("b", encoding="utf-8")
    (tmp_path / "Src").mkdir()

    matches = _names(
        FindQuery(
            root=tmp_path,
            pattern="readme.md",
            respect_gitignore=False,
        )
    )
    nothing = _names(
        FindQuery(
            root=tmp_path,
            pattern="missing",
            respect_gitignore=False,
        )
    )

    assert matches == {"README.MD"}
    assert nothing == set()


def test_find_hides_dot_entries_until_requested(
    tmp_path: Path,
    hide: Callable[[Path], None],
) -> None:
    secret = tmp_path / ".secret"
    secret.write_text("x", encoding="utf-8")
    hide(secret)
    (tmp_path / "notes.txt").write_text("y", encoding="utf-8")

    hidden = _names(
        FindQuery(
            root=tmp_path,
            pattern="*",
            respect_gitignore=False,
        )
    )
    shown = _names(
        FindQuery(
            root=tmp_path,
            pattern="*",
            show_hidden=True,
            respect_gitignore=False,
        )
    )

    assert hidden == {"notes.txt"}
    assert shown == {"notes.txt", ".secret"}


def test_find_respects_gitignore(tmp_path: Path) -> None:
    (tmp_path / ".gitignore").write_text(
        "secret.txt\n",
        encoding="utf-8",
    )
    (tmp_path / "secret.txt").write_text("x", encoding="utf-8")
    (tmp_path / "notes.txt").write_text("y", encoding="utf-8")

    assert _names(
        FindQuery(
            root=tmp_path,
            pattern="*",
            show_hidden=True,
        )
    ) == {".gitignore", "notes.txt"}
