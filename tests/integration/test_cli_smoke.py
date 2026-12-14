# tests/integration/test_cli_smoke.py

from pathlib import Path

from treexx.cli.args import CLIArguments
from treexx.cli.router import route


def test_tree_ls_find_and_du_share_one_project_root(
    tmp_path: Path,
) -> None:
    (tmp_path / ".gitignore").write_text(
        "ignored.txt\n",
        encoding="utf-8",
    )
    (tmp_path / "ignored.txt").write_text("x", encoding="utf-8")
    (tmp_path / "app").mkdir()
    (tmp_path / "app" / "main.py").write_text(
        "print('ok')\n",
        encoding="utf-8",
    )

    tree_output = route(
        CLIArguments(
            command="tree",
            root=tmp_path,
            show_files=True,
            show_hidden=True,
        )
    )
    ls_output = route(
        CLIArguments(
            command="ls",
            root=tmp_path,
        )
    )
    find_output = route(
        CLIArguments(
            command="find",
            root=tmp_path,
            pattern="*",
            show_hidden=True,
        )
    )
    du_output = route(
        CLIArguments(
            command="du",
            root=tmp_path,
            show_hidden=True,
        )
    )
    visible_bytes = (tmp_path / ".gitignore").stat().st_size + (
        tmp_path / "app" / "main.py"
    ).stat().st_size

    assert tree_output.splitlines() == [
        f"{tmp_path.resolve().name}/",
        "\u251c\u2500\u2500 app/",
        "\u2502   \u2514\u2500\u2500 main.py",
        "\u2514\u2500\u2500 .gitignore",
    ]
    assert _listed_names(ls_output) == ["app", ".gitignore"]
    assert find_output.splitlines() == [
        "app",
        "app/main.py",
        ".gitignore",
    ]
    assert du_output == f"{visible_bytes:.2f} B"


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
