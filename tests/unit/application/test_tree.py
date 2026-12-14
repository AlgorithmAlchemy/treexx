# tests/unit/application/test_tree.py

from collections.abc import Callable
from pathlib import Path

from treexx.application.dto.query import TreeQuery
from treexx.application.use_cases.tree import TreeUseCase


def _names(query: TreeQuery) -> set[str]:
    return {
        entry.relative_path.as_posix() for entry in TreeUseCase.execute(query)
    }


def test_tree_lists_directories_until_files_are_requested(
    tmp_path: Path,
) -> None:
    (tmp_path / "notes.txt").write_text("n", encoding="utf-8")
    (tmp_path / "src").mkdir()

    directories = _names(
        TreeQuery(root=tmp_path, respect_gitignore=False),
    )
    everything = _names(
        TreeQuery(
            root=tmp_path,
            show_all=True,
            respect_gitignore=False,
        ),
    )

    assert directories == {"src"}
    assert everything == {"src", "notes.txt"}


def test_tree_depth_keeps_the_boundary_and_drops_deeper_levels(
    tmp_path: Path,
) -> None:
    nested = tmp_path / "src" / "pkg"
    nested.mkdir(parents=True)
    (nested / "main.py").write_text("x", encoding="utf-8")

    assert (
        _names(
            TreeQuery(
                root=tmp_path,
                show_all=True,
                max_depth=0,
                respect_gitignore=False,
            )
        )
        == set()
    )
    assert _names(
        TreeQuery(
            root=tmp_path,
            show_all=True,
            max_depth=1,
            respect_gitignore=False,
        )
    ) == {"src"}
    assert _names(
        TreeQuery(
            root=tmp_path,
            show_all=True,
            max_depth=2,
            respect_gitignore=False,
        )
    ) == {"src", "src/pkg"}
    assert "src/pkg/main.py" in _names(
        TreeQuery(
            root=tmp_path,
            show_all=True,
            respect_gitignore=False,
        )
    )


def test_tree_depth_keeps_directories_after_a_deeper_one(
    tmp_path: Path,
) -> None:
    nested = tmp_path / "a" / "nested"
    nested.mkdir(parents=True)
    (tmp_path / "b").mkdir()

    assert _names(
        TreeQuery(
            root=tmp_path,
            show_all=True,
            max_depth=1,
            respect_gitignore=False,
        )
    ) == {"a", "b"}


def test_tree_skips_files_and_keeps_later_directories(
    tmp_path: Path,
) -> None:
    source = tmp_path / "a"
    source.mkdir()
    (source / "notes.txt").write_text("n", encoding="utf-8")
    (tmp_path / "b").mkdir()

    assert _names(
        TreeQuery(root=tmp_path, respect_gitignore=False),
    ) == {"a", "b"}


def test_tree_hides_dot_entries_until_requested(
    tmp_path: Path,
    hide: Callable[[Path], None],
) -> None:
    secret = tmp_path / ".secret"
    secret.write_text("x", encoding="utf-8")
    hide(secret)
    (tmp_path / "src").mkdir()

    hidden = _names(
        TreeQuery(
            root=tmp_path,
            show_all=True,
            respect_gitignore=False,
        )
    )
    shown = _names(
        TreeQuery(
            root=tmp_path,
            show_all=True,
            show_hidden=True,
            respect_gitignore=False,
        )
    )

    assert hidden == {"src"}
    assert shown == {"src", ".secret"}


def test_tree_respects_gitignore(tmp_path: Path) -> None:
    (tmp_path / ".gitignore").write_text(
        "secret.txt\n",
        encoding="utf-8",
    )
    (tmp_path / "secret.txt").write_text("x", encoding="utf-8")
    (tmp_path / "notes.txt").write_text("y", encoding="utf-8")

    entries = _names(
        TreeQuery(
            root=tmp_path,
            show_all=True,
            show_hidden=True,
        )
    )

    assert "secret.txt" not in entries
    assert "notes.txt" in entries
