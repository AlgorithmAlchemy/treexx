from pathlib import Path

import pytest

from treexx.application.dto.query import TreeQuery
from treexx.application.use_cases.tree import TreeUseCase
from treexx.cli.args import parse_args
from treexx.cli.router import route
from treexx.core.filtering.gitignore import GitIgnore


def test_custom_ignore_file_replaces_default(tmp_path: Path) -> None:
    (tmp_path / ".gitignore").write_text("git.txt\n", encoding="utf-8")
    (tmp_path / ".dockerignore").write_text("docker.txt\n", encoding="utf-8")
    rules = GitIgnore(tmp_path, (".dockerignore",))
    assert rules.is_ignored(tmp_path / "docker.txt")
    assert not rules.is_ignored(tmp_path / "git.txt")


def test_multiple_files_and_nested_rules(tmp_path: Path) -> None:
    nested = tmp_path / "src"
    nested.mkdir()
    (tmp_path / ".gitignore").write_text("*.log\n", encoding="utf-8")
    (tmp_path / ".dockerignore").write_text("*.tmp\n", encoding="utf-8")
    (nested / ".dockerignore").write_text("!keep.tmp\n", encoding="utf-8")
    rules = GitIgnore(tmp_path, (".gitignore", ".dockerignore"))
    assert rules.is_ignored(nested / "drop.log")
    assert rules.is_ignored(nested / "drop.tmp")
    assert not rules.is_ignored(nested / "keep.tmp")


def test_later_ignore_file_can_restore_a_match(tmp_path: Path) -> None:
    (tmp_path / ".gitignore").write_text("*.log\n", encoding="utf-8")
    (tmp_path / ".dockerignore").write_text("!keep.log\n", encoding="utf-8")
    rules = GitIgnore(tmp_path, (".gitignore", ".dockerignore"))
    assert rules.is_ignored(tmp_path / "drop.log")
    assert not rules.is_ignored(tmp_path / "keep.log")
    reversed_rules = GitIgnore(tmp_path, (".dockerignore", ".gitignore"))
    assert reversed_rules.is_ignored(tmp_path / "keep.log")


@pytest.mark.parametrize("name", ["", ".", "..", "nested/rules"])
def test_invalid_ignore_file_names_are_rejected(
    tmp_path: Path, name: str
) -> None:
    with pytest.raises(ValueError, match="Ignore files must be file names"):
        GitIgnore(tmp_path, (name,))


def test_empty_ignore_file_selection_disables_matching(tmp_path: Path) -> None:
    (tmp_path / ".gitignore").write_text("*\n", encoding="utf-8")
    assert not GitIgnore(tmp_path, ()).is_ignored(tmp_path / "file.txt")


def test_cli_and_library_use_selected_files(tmp_path: Path) -> None:
    (tmp_path / ".dockerignore").write_text("drop/\n", encoding="utf-8")
    (tmp_path / "drop").mkdir()
    (tmp_path / "keep").mkdir()
    query = TreeQuery(root=tmp_path, ignore_files=(".dockerignore",))
    assert [entry.name for entry in TreeUseCase.execute(query)] == ["keep"]
    args = parse_args(
        ["tree", str(tmp_path), "--ignore-file", ".dockerignore"]
    )
    assert "drop" not in route(args)
    listing = parse_args(["tree", str(tmp_path), "--list-ignore-files"])
    assert route(listing) == ".dockerignore"


@pytest.mark.parametrize(
    ("flags", "expected"),
    [
        (["--ignore-file", ".dockerignore"], {"git_only"}),
        (
            ["--ignore-file", ".gitignore", "--ignore-file", ".dockerignore"],
            set(),
        ),
        (["--no-ignore"], {"git_only", "docker_only"}),
    ],
)
def test_default_tree_ignore_flags(
    tmp_path: Path, flags: list[str], expected: set[str]
) -> None:
    for name in ("git_only", "docker_only"):
        (tmp_path / name).mkdir()
    (tmp_path / ".gitignore").write_text("git_only/\n", encoding="utf-8")
    (tmp_path / ".dockerignore").write_text("docker_only/\n", encoding="utf-8")
    output = route(parse_args([str(tmp_path), *flags]))
    for name in ("git_only", "docker_only"):
        assert (f"{name}/" in output) == (name in expected)
