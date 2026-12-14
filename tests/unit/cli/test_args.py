# tests/unit/cli/test_args.py

import sys
from pathlib import Path

import pytest

from treexx.cli.args import parse_args


def test_parse_args_defaults_to_tree() -> None:
    arguments = parse_args([])

    assert arguments.command == "tree"
    assert arguments.show_files is False
    assert arguments.output_format == "text"
    assert arguments.respect_gitignore is True
    assert arguments.show_hidden is False


def test_parse_args_reads_sys_argv(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(sys, "argv", ["treex", "ls"])

    arguments = parse_args()

    assert arguments.command == "ls"
    assert arguments.root == Path.cwd()


@pytest.mark.parametrize(
    "argv",
    [
        ["/f"],
        ["/F"],
        ["-f"],
        ["--files"],
        ["/files"],
    ],
)
def test_parse_args_file_flags(argv: list[str]) -> None:
    arguments = parse_args(argv)

    assert arguments.command == "tree"
    assert arguments.show_files is True


def test_parse_args_long_flags_together() -> None:
    arguments = parse_args(
        ["--files", "--hidden", "--no-ignore", "--json"],
    )

    assert arguments.command == "tree"
    assert arguments.show_files is True
    assert arguments.show_hidden is True
    assert arguments.respect_gitignore is False
    assert arguments.output_format == "json"


def test_parse_args_json_slash_flag() -> None:
    arguments = parse_args(["/json"])

    assert arguments.command == "tree"
    assert arguments.output_format == "json"


def test_parse_args_hidden_and_no_ignore() -> None:
    arguments = parse_args(["/hidden", "/no-ignore"])

    assert arguments.show_hidden is True
    assert arguments.respect_gitignore is False


def test_parse_args_keeps_unknown_slash_and_double_slash() -> None:
    unknown = parse_args(["tree", "/nope"])
    doubled = parse_args(["tree", "//keep"])

    assert unknown.root == Path("/nope")
    assert doubled.root == Path("//keep")


def test_parse_args_bare_word_is_not_a_flag(
    tmp_path: Path,
) -> None:
    root = tmp_path / "files"
    root.mkdir()

    arguments = parse_args([str(root)])

    assert arguments.command == "tree"
    assert arguments.show_files is False
    assert arguments.root == root


@pytest.mark.parametrize("flag", ["-h", "--help"])
def test_parse_args_help_is_not_rewritten_into_tree(
    flag: str,
    capsys: pytest.CaptureFixture[str],
) -> None:
    with pytest.raises(SystemExit) as caught:
        parse_args([flag])

    assert caught.value.code == 0
    assert "tree" in capsys.readouterr().out


def test_parse_args_find_without_pattern() -> None:
    arguments = parse_args(["find"])

    assert arguments.command == "find"
    assert arguments.pattern == "*"


def test_parse_args_find_pattern_and_root(
    tmp_path: Path,
) -> None:
    arguments = parse_args(["find", "*.py", str(tmp_path)])

    assert arguments.pattern == "*.py"
    assert arguments.root == tmp_path
    assert arguments.command == "find"


def test_parse_args_ls_json(tmp_path: Path) -> None:
    arguments = parse_args(["ls", str(tmp_path), "--json"])

    assert arguments.command == "ls"
    assert arguments.root == tmp_path
    assert arguments.output_format == "json"


def test_parse_args_du_records_json_flag(tmp_path: Path) -> None:
    arguments = parse_args(["du", str(tmp_path), "--json"])

    assert arguments.command == "du"
    assert arguments.root == tmp_path
    assert arguments.output_format == "json"
