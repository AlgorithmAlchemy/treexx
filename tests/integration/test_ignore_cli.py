import os
import subprocess
import sysconfig
from pathlib import Path

import pytest


@pytest.mark.parametrize(
    ("arguments", "visible", "excluded"),
    [
        (["--ignore-file", ".dockerignore"], ["git_only"], ["docker_only"]),
        (
            ["--ignore-file", ".gitignore", "--ignore-file", ".dockerignore"],
            ["shared"],
            ["git_only", "docker_only"],
        ),
        (["--no-ignore"], ["git_only", "docker_only", "shared"], []),
    ],
)
def test_treex_ignore_options(
    tmp_path: Path,
    arguments: list[str],
    visible: list[str],
    excluded: list[str],
) -> None:
    _create_project(tmp_path)
    output = _run_treex(tmp_path, arguments)
    for name in visible:
        assert f"{name}/" in output
    for name in excluded:
        assert f"{name}/" not in output


def test_treex_lists_available_ignore_files(tmp_path: Path) -> None:
    _create_project(tmp_path)
    assert _run_treex(tmp_path, ["--list-ignore-files"]).splitlines() == [
        ".gitignore",
        ".dockerignore",
    ]


def _create_project(root: Path) -> None:
    for name in ("git_only", "docker_only", "shared"):
        (root / name).mkdir()
    (root / ".gitignore").write_text("git_only/\n", encoding="utf-8")
    (root / ".dockerignore").write_text("docker_only/\n", encoding="utf-8")


def _run_treex(root: Path, arguments: list[str]) -> str:
    executable = Path(sysconfig.get_path("scripts")) / (
        "treex.exe" if os.name == "nt" else "treex"
    )
    result = subprocess.run(
        [str(executable), *arguments],
        cwd=root,
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
        env={**os.environ, "PYTHONIOENCODING": "utf-8"},
    )
    return result.stdout
