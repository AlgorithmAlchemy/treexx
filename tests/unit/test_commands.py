# tests/unit/test_commands.py

import json
import os
import subprocess
from pathlib import Path

from treexx.application.dto.query import FindQuery, ListQuery
from treexx.application.use_cases.find import FindUseCase
from treexx.application.use_cases.ls import LsUseCase
from treexx.cli.args import CLIArguments
from treexx.cli.router import route


def test_route_tree_lists_directories_only(
    tmp_path: Path,
) -> None:
    (tmp_path / "notes.txt").write_text("n", encoding="utf-8")
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "main.py").write_text(
        "m",
        encoding="utf-8",
    )

    output = route(
        CLIArguments(
            command="tree",
            root=tmp_path,
            respect_gitignore=False,
        )
    )

    assert output.splitlines() == [
        f"{tmp_path.resolve().name}/",
        "\u2514\u2500\u2500 src/",
    ]


def test_route_tree_includes_files_when_requested(
    tmp_path: Path,
) -> None:
    (tmp_path / "notes.txt").write_text("n", encoding="utf-8")
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "main.py").write_text(
        "m",
        encoding="utf-8",
    )

    output = route(
        CLIArguments(
            command="tree",
            root=tmp_path,
            show_files=True,
            respect_gitignore=False,
        )
    )

    assert output.splitlines()[0] == f"{tmp_path.resolve().name}/"
    assert "notes.txt" in output
    assert "main.py" in output
    assert "src/" in output


def test_route_tree_json_is_a_list(tmp_path: Path) -> None:
    (tmp_path / "notes.txt").write_text("n", encoding="utf-8")
    (tmp_path / "src").mkdir()

    output = route(
        CLIArguments(
            command="tree",
            root=tmp_path,
            show_files=True,
            respect_gitignore=False,
            output_format="json",
        )
    )

    payload = json.loads(output)

    assert isinstance(payload, list)
    assert {item["name"] for item in payload} == {
        "notes.txt",
        "src",
    }


def test_ls_returns_direct_children_only(
    tmp_path: Path,
) -> None:
    (tmp_path / "notes.txt").write_text("n", encoding="utf-8")
    nested = tmp_path / "src"
    nested.mkdir()
    (nested / "main.py").write_text("m", encoding="utf-8")

    entries = list(
        LsUseCase.execute(
            ListQuery(
                root=tmp_path,
                respect_gitignore=False,
            )
        )
    )

    assert {entry.relative_path.as_posix() for entry in entries} == {
        "notes.txt",
        "src",
    }


def test_ls_respects_gitignore_unless_disabled(
    tmp_path: Path,
) -> None:
    (tmp_path / ".gitignore").write_text(
        "secret.txt\n",
        encoding="utf-8",
    )
    (tmp_path / "secret.txt").write_text("x", encoding="utf-8")
    (tmp_path / "visible.txt").write_text("y", encoding="utf-8")

    filtered = route(
        CLIArguments(
            command="ls",
            root=tmp_path,
        )
    )
    unfiltered = route(
        CLIArguments(
            command="ls",
            root=tmp_path,
            respect_gitignore=False,
        )
    )

    assert "visible.txt" in filtered
    assert "secret.txt" not in filtered
    assert "secret.txt" in unfiltered


def test_ls_text_matches_powershell(tmp_path: Path) -> None:
    if os.name != "nt":
        return

    (tmp_path / "src").mkdir()
    (tmp_path / "notes.txt").write_text(
        "abcd",
        encoding="utf-8",
    )

    output = route(
        CLIArguments(
            command="ls",
            root=tmp_path,
            respect_gitignore=False,
        )
    )
    expected = _powershell_listing(tmp_path)

    assert _content_lines(output) == _content_lines(expected)


def _powershell_listing(root: Path) -> str:
    command = (
        "[Console]::OutputEncoding = "
        "[System.Text.Encoding]::UTF8; "
        "Get-ChildItem -LiteralPath "
        f"'{root}' | Out-String -Width 220"
    )
    result = subprocess.run(
        [
            "powershell",
            "-NoProfile",
            "-Command",
            command,
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    assert result.returncode == 0, result.stderr
    return result.stdout


def _content_lines(output: str) -> list[str]:
    return [line.rstrip() for line in output.splitlines() if line.strip()]


def test_ls_json_is_a_list(tmp_path: Path) -> None:
    (tmp_path / "notes.txt").write_text("n", encoding="utf-8")

    output = route(
        CLIArguments(
            command="ls",
            root=tmp_path,
            respect_gitignore=False,
            output_format="json",
        )
    )

    payload = json.loads(output)

    assert [item["name"] for item in payload] == ["notes.txt"]


def test_find_respects_gitignore_unless_disabled(
    tmp_path: Path,
) -> None:
    (tmp_path / ".gitignore").write_text(
        "secret.txt\n",
        encoding="utf-8",
    )
    (tmp_path / "secret.txt").write_text("x", encoding="utf-8")
    nested = tmp_path / "src"
    nested.mkdir()
    (nested / "secret.txt").write_text("x", encoding="utf-8")
    (nested / "main.py").write_text("y", encoding="utf-8")

    filtered = route(
        CLIArguments(
            command="find",
            root=tmp_path,
            pattern="*",
        )
    )
    unfiltered = route(
        CLIArguments(
            command="find",
            root=tmp_path,
            pattern="secret.txt",
            respect_gitignore=False,
        )
    )

    assert "src/main.py" in filtered
    assert "secret.txt" not in filtered
    assert "src/secret.txt" not in filtered
    assert set(_content_lines(unfiltered)) == {
        "secret.txt",
        "src/secret.txt",
    }


def test_find_star_matches_every_name(tmp_path: Path) -> None:
    (tmp_path / "notes.txt").write_text("n", encoding="utf-8")
    (tmp_path / "src").mkdir()

    entries = list(
        FindUseCase.execute(
            FindQuery(
                root=tmp_path,
                pattern="*",
                respect_gitignore=False,
            )
        )
    )

    assert {entry.name for entry in entries} == {
        "notes.txt",
        "src",
    }


def test_du_respects_gitignore_unless_disabled(
    tmp_path: Path,
) -> None:
    ignore_rule = "secret.txt\n"
    (tmp_path / ".gitignore").write_text(
        ignore_rule,
        encoding="utf-8",
    )
    (tmp_path / "visible.txt").write_text(
        "abcd",
        encoding="utf-8",
    )
    (tmp_path / "secret.txt").write_text(
        "xyz",
        encoding="utf-8",
    )
    nested = tmp_path / "src"
    nested.mkdir()
    (nested / "main.py").write_text("hi", encoding="utf-8")
    (nested / "secret.txt").write_text(
        "nnnn",
        encoding="utf-8",
    )

    filtered = route(
        CLIArguments(
            command="du",
            root=tmp_path,
            show_hidden=True,
        )
    )
    unfiltered = route(
        CLIArguments(
            command="du",
            root=tmp_path,
            show_hidden=True,
            respect_gitignore=False,
        )
    )

    visible_bytes = (
        (tmp_path / ".gitignore").stat().st_size
        + (tmp_path / "visible.txt").stat().st_size
        + (nested / "main.py").stat().st_size
    )
    ignored_bytes = (tmp_path / "secret.txt").stat().st_size + (
        nested / "secret.txt"
    ).stat().st_size

    assert filtered == f"{visible_bytes:.2f} B"
    assert unfiltered == f"{visible_bytes + ignored_bytes:.2f} B"


def test_du_stays_human_readable(tmp_path: Path) -> None:
    (tmp_path / "notes.txt").write_text(
        "abcd",
        encoding="utf-8",
    )

    output = route(
        CLIArguments(
            command="du",
            root=tmp_path,
            respect_gitignore=False,
            output_format="json",
        )
    )

    assert output == "4.00 B"
