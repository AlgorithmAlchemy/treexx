# tests/unit/cli/test_router.py

import json
import os
from collections.abc import Callable
from pathlib import Path

import pytest

from treexx.cli.args import CLIArguments
from treexx.cli.router import _root_label, route


def test_route_tree_lists_directories_only(tmp_path: Path) -> None:
    (tmp_path / "notes.txt").write_text("n", encoding="utf-8")
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "main.py").write_text("m", encoding="utf-8")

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
    (tmp_path / "src" / "main.py").write_text("m", encoding="utf-8")

    output = route(
        CLIArguments(
            command="tree",
            root=tmp_path,
            show_files=True,
            respect_gitignore=False,
        )
    )

    assert output.splitlines() == [
        f"{tmp_path.resolve().name}/",
        "\u251c\u2500\u2500 src/",
        "\u2502   \u2514\u2500\u2500 main.py",
        "\u2514\u2500\u2500 notes.txt",
    ]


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

    assert [item["name"] for item in payload] == ["src", "notes.txt"]
    assert [item["type"] for item in payload] == ["directory", "file"]


def test_route_tree_hides_dot_entries_until_requested(
    tmp_path: Path,
    hide: Callable[[Path], None],
) -> None:
    secret = tmp_path / ".secret"
    secret.write_text("x", encoding="utf-8")
    hide(secret)
    (tmp_path / "src").mkdir()

    hidden = route(
        CLIArguments(
            command="tree",
            root=tmp_path,
            show_files=True,
            respect_gitignore=False,
        )
    )
    shown = route(
        CLIArguments(
            command="tree",
            root=tmp_path,
            show_files=True,
            show_hidden=True,
            respect_gitignore=False,
        )
    )

    root_name = tmp_path.resolve().name
    assert hidden.splitlines() == [
        f"{root_name}/",
        "\u2514\u2500\u2500 src/",
    ]
    assert shown.splitlines() == [
        f"{root_name}/",
        "\u251c\u2500\u2500 src/",
        "\u2514\u2500\u2500 .secret",
    ]


def test_route_ls_includes_dot_entries(
    tmp_path: Path,
    hide: Callable[[Path], None],
) -> None:
    secret = tmp_path / ".secret"
    secret.write_text("x", encoding="utf-8")
    hide(secret)
    (tmp_path / "notes.txt").write_text("y", encoding="utf-8")

    output = route(
        CLIArguments(
            command="ls",
            root=tmp_path,
            respect_gitignore=False,
        )
    )

    assert _listed_names(output) == [".secret", "notes.txt"]


def test_ls_respects_gitignore_unless_disabled(tmp_path: Path) -> None:
    (tmp_path / ".gitignore").write_text(
        "secret.txt\n",
        encoding="utf-8",
    )
    (tmp_path / "secret.txt").write_text("x", encoding="utf-8")
    (tmp_path / "visible.txt").write_text("y", encoding="utf-8")

    filtered = route(CLIArguments(command="ls", root=tmp_path))
    unfiltered = route(
        CLIArguments(
            command="ls",
            root=tmp_path,
            respect_gitignore=False,
        )
    )

    assert _listed_names(filtered) == [".gitignore", "visible.txt"]
    assert _listed_names(unfiltered) == [
        ".gitignore",
        "secret.txt",
        "visible.txt",
    ]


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

    assert [item["name"] for item in json.loads(output)] == ["notes.txt"]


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

    filtered = route(CLIArguments(command="find", root=tmp_path, pattern="*"))
    unfiltered = route(
        CLIArguments(
            command="find",
            root=tmp_path,
            pattern="secret.txt",
            respect_gitignore=False,
        )
    )

    expected = ["src", "src/main.py"]
    if os.name == "nt":
        expected.append(".gitignore")
    assert _content_lines(filtered) == expected
    assert _content_lines(unfiltered) == [
        "src/secret.txt",
        "secret.txt",
    ]


def test_find_json_is_a_list(tmp_path: Path) -> None:
    (tmp_path / "notes.txt").write_text("n", encoding="utf-8")
    (tmp_path / "src").mkdir()

    output = route(
        CLIArguments(
            command="find",
            root=tmp_path,
            pattern="*.txt",
            respect_gitignore=False,
            output_format="json",
        )
    )
    payload = json.loads(output)

    assert [item["name"] for item in payload] == ["notes.txt"]
    assert payload[0]["type"] == "file"


def test_find_without_a_pattern_matches_every_name(
    tmp_path: Path,
) -> None:
    (tmp_path / "notes.txt").write_text("n", encoding="utf-8")
    (tmp_path / "src").mkdir()

    output = route(
        CLIArguments(
            command="find",
            root=tmp_path,
            pattern=None,
            respect_gitignore=False,
        )
    )

    assert set(_content_lines(output)) == {"notes.txt", "src"}


def test_du_respects_gitignore_unless_disabled(tmp_path: Path) -> None:
    (tmp_path / ".gitignore").write_text(
        "secret.txt\n",
        encoding="utf-8",
    )
    (tmp_path / "visible.txt").write_text("abcd", encoding="utf-8")
    (tmp_path / "secret.txt").write_text("xyz", encoding="utf-8")
    nested = tmp_path / "src"
    nested.mkdir()
    (nested / "main.py").write_text("hi", encoding="utf-8")
    (nested / "secret.txt").write_text("nnnn", encoding="utf-8")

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
    (tmp_path / "notes.txt").write_text("abcd", encoding="utf-8")

    output = route(
        CLIArguments(
            command="du",
            root=tmp_path,
            respect_gitignore=False,
            output_format="json",
        )
    )

    assert output == "4.00 B"


@pytest.mark.parametrize(
    ("size", "label"),
    [
        (0, "0.00 B"),
        (1023, "1023.00 B"),
        (1024, "1.00 KB"),
        (1536, "1.50 KB"),
        (1024**2, "1.00 MB"),
        (1024**3, "1.00 GB"),
        (1024**4, "1.00 TB"),
        (5 * 1024**5, "5120.00 TB"),
    ],
)
def test_du_formats_byte_units(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    size: int,
    label: str,
) -> None:
    monkeypatch.setattr(
        "treexx.cli.router.DiskUsageUseCase.execute",
        lambda query: size,
    )

    assert route(CLIArguments(command="du", root=tmp_path)) == label


def test_route_rejects_unknown_command(tmp_path: Path) -> None:
    with pytest.raises(ValueError) as caught:
        route(CLIArguments(command="stats", root=tmp_path))

    assert str(caught.value) == "Unsupported command: stats"


def test_root_label_uses_the_directory_name(tmp_path: Path) -> None:
    assert _root_label(tmp_path) == tmp_path.resolve().name


def test_root_label_uses_a_drive_anchor(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _patch_resolved(monkeypatch, name="", anchor="C:\\", text="C:\\")

    assert _root_label(Path(".")) == "C:"


def test_root_label_uses_resolved_text_for_a_bare_root(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _patch_resolved(monkeypatch, name="", anchor="/", text="/")

    assert _root_label(Path(".")) == "/"


class _Resolved:
    def __init__(self, name: str, anchor: str, text: str) -> None:
        self.name = name
        self.anchor = anchor
        self._text = text

    def __str__(self) -> str:
        return self._text


def _patch_resolved(
    monkeypatch: pytest.MonkeyPatch,
    *,
    name: str,
    anchor: str,
    text: str,
) -> None:
    resolved = _Resolved(name, anchor, text)
    monkeypatch.setattr(Path, "expanduser", lambda self: self)
    monkeypatch.setattr(Path, "resolve", lambda self: resolved)


def _content_lines(output: str) -> list[str]:
    return [line.rstrip() for line in output.splitlines() if line.strip()]


def _listed_names(output: str) -> list[str]:
    names: list[str] = []
    for line in output.splitlines():
        if (
            not line
            or line.startswith(" ")
            or line.startswith("Mode")
            or line.startswith("----")
        ):
            continue
        names.append(line.rsplit(" ", 1)[-1])
    return names
