# tests/unit/test_args.py

import os
import subprocess
import sys
from pathlib import Path

import pytest

from treexx.cli.args import parse_args


def test_parse_args_defaults_to_tree() -> None:
    arguments = parse_args([])

    assert arguments.command == "tree"
    assert arguments.show_files is False
    assert arguments.output_format == "text"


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


def test_parse_args_json_slash_flag() -> None:
    arguments = parse_args(["/json"])

    assert arguments.command == "tree"
    assert arguments.output_format == "json"


def test_parse_args_hidden_and_no_ignore() -> None:
    arguments = parse_args(["/hidden", "/no-ignore"])

    assert arguments.show_hidden is True
    assert arguments.respect_gitignore is False


def test_parse_args_bare_word_is_not_a_flag(
    tmp_path: Path,
) -> None:
    root = tmp_path / "files"
    root.mkdir()

    arguments = parse_args([str(root)])

    assert arguments.command == "tree"
    assert arguments.show_files is False
    assert arguments.root == root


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


def test_python_module_help() -> None:
    src = Path(__file__).resolve().parents[2] / "src"
    env = os.environ.copy()
    env["PYTHONPATH"] = os.pathsep.join(
        [str(src), env.get("PYTHONPATH", "")],
    )

    result = subprocess.run(
        [sys.executable, "-m", "treexx", "--help"],
        capture_output=True,
        text=True,
        check=False,
        env=env,
    )

    assert result.returncode == 0
    assert "tree" in result.stdout
    assert "ls" in result.stdout
    assert "find" in result.stdout
    assert "du" in result.stdout
