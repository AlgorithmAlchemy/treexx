# tests/unit/core/test_gitignore.py

from pathlib import Path

import pytest

from treexx.core.filtering.gitignore import GitIgnore


def test_missing_gitignore_ignores_nothing(tmp_path: Path) -> None:
    rules = GitIgnore(tmp_path)

    assert rules.is_ignored(tmp_path / "notes.txt") is False


def test_root_itself_is_never_ignored(tmp_path: Path) -> None:
    (tmp_path / ".gitignore").write_text("*\n", encoding="utf-8")

    assert GitIgnore(tmp_path).is_ignored(tmp_path) is False


def test_comments_are_not_patterns(tmp_path: Path) -> None:
    (tmp_path / ".gitignore").write_text(
        "# secret.txt\n",
        encoding="utf-8",
    )

    assert GitIgnore(tmp_path).is_ignored(tmp_path / "secret.txt") is False


def test_relative_paths_are_resolved_inside_the_root(
    tmp_path: Path,
) -> None:
    (tmp_path / ".gitignore").write_text(
        "drop.log\n",
        encoding="utf-8",
    )
    rules = GitIgnore(tmp_path)

    assert rules.is_ignored(Path("drop.log")) is True
    assert rules.is_ignored(Path("keep.txt")) is False


def test_negation_restores_a_previously_ignored_name(
    tmp_path: Path,
) -> None:
    (tmp_path / ".gitignore").write_text(
        "*.log\n!keep.log\n",
        encoding="utf-8",
    )
    rules = GitIgnore(tmp_path)

    assert rules.is_ignored(tmp_path / "drop.log") is True
    assert rules.is_ignored(tmp_path / "keep.log") is False


def test_nested_gitignore_can_unignore_a_file(
    tmp_path: Path,
) -> None:
    source = tmp_path / "src"
    source.mkdir()
    (tmp_path / ".gitignore").write_text("*.log\n", encoding="utf-8")
    (source / ".gitignore").write_text("!keep.log\n", encoding="utf-8")
    rules = GitIgnore(tmp_path)

    assert rules.is_ignored(source / "keep.log") is False
    assert rules.is_ignored(source / "drop.log") is True
    assert rules.is_ignored(tmp_path / "drop.log") is True


def test_ignored_parent_directory_hides_its_children(
    tmp_path: Path,
) -> None:
    build = tmp_path / "build"
    build.mkdir()
    (tmp_path / ".gitignore").write_text("build/\n", encoding="utf-8")
    (build / ".gitignore").write_text("!keep.log\n", encoding="utf-8")
    rules = GitIgnore(tmp_path)

    assert rules.is_ignored(build, is_dir=True) is True
    assert rules.is_ignored(build / "keep.log") is True


def test_directory_pattern_does_not_match_a_file(
    tmp_path: Path,
) -> None:
    (tmp_path / ".gitignore").write_text("logs/\n", encoding="utf-8")
    rules = GitIgnore(tmp_path)
    logs = tmp_path / "logs"

    assert rules.is_ignored(logs, is_dir=False) is False
    assert rules.is_ignored(logs, is_dir=True) is True


def test_rules_outside_the_root_are_rejected(tmp_path: Path) -> None:
    rules = GitIgnore(tmp_path)
    outside = tmp_path.parent / "other"

    with pytest.raises(ValueError) as caught:
        rules.is_ignored(outside)

    assert str(caught.value) == (
        f"Path is outside the root directory: {outside}"
    )


def test_unreadable_gitignore_is_treated_as_empty(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    (tmp_path / ".gitignore").write_text("*.pyc\n", encoding="utf-8")
    original = Path.read_text

    def boom(self: Path, *args: object, **kwargs: object) -> str:
        if self.name == ".gitignore":
            raise OSError("locked")
        return original(self, *args, **kwargs)

    monkeypatch.setattr(Path, "read_text", boom)
    rules = GitIgnore(tmp_path)

    assert rules.is_ignored(tmp_path / "app.pyc") is False
    assert rules.is_ignored(tmp_path / "app.pyc") is False


def test_gitignore_contents_are_read_once(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    (tmp_path / ".gitignore").write_text("*.pyc\n", encoding="utf-8")
    original = Path.read_text
    reads = 0

    def counting(self: Path, *args: object, **kwargs: object) -> str:
        nonlocal reads
        if self.name == ".gitignore":
            reads += 1
        return original(self, *args, **kwargs)

    monkeypatch.setattr(Path, "read_text", counting)
    rules = GitIgnore(tmp_path)

    assert rules.is_ignored(tmp_path / "app.pyc") is True
    assert rules.is_ignored(tmp_path / "app.pyc") is True
    assert reads == 1


def test_omitted_is_dir_uses_file_rules(tmp_path: Path) -> None:
    (tmp_path / ".gitignore").write_text(
        "logs/\n",
        encoding="utf-8",
    )
    logs = tmp_path / "logs"
    logs.mkdir()
    rules = GitIgnore(tmp_path)

    assert rules.is_ignored(logs) is False
    assert rules.is_ignored(logs, is_dir=True) is True


def test_nested_rules_apply_when_a_parent_has_no_file(
    tmp_path: Path,
) -> None:
    source = tmp_path / "src"
    source.mkdir()
    (source / ".gitignore").write_text(
        "secret.txt\n",
        encoding="utf-8",
    )
    rules = GitIgnore(tmp_path)

    assert rules.is_ignored(source / "secret.txt") is True
    assert rules.is_ignored(source / "keep.txt") is False


def test_root_marker_pattern_does_not_hide_files(
    tmp_path: Path,
) -> None:
    (tmp_path / ".gitignore").write_text(".\n", encoding="utf-8")
    rules = GitIgnore(tmp_path)

    assert rules.is_ignored(tmp_path / "notes.txt") is False


def test_directory_can_ignore_itself_with_its_own_rules(
    tmp_path: Path,
) -> None:
    build = tmp_path / "build"
    build.mkdir()
    (build / ".gitignore").write_text(".\n", encoding="utf-8")
    rules = GitIgnore(tmp_path)

    assert rules.is_ignored(build, is_dir=True) is True


def test_invalid_utf8_in_gitignore_still_applies_rules(
    tmp_path: Path,
) -> None:
    (tmp_path / ".gitignore").write_bytes(b"secret.txt\n\xff\n")
    rules = GitIgnore(tmp_path)

    assert rules.is_ignored(tmp_path / "secret.txt") is True
