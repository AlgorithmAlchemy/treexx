# tests/integration/test_ls_powershell.py

import os
import subprocess
from pathlib import Path

import pytest

from treexx.cli.args import CLIArguments
from treexx.cli.router import route


@pytest.mark.skipif(os.name != "nt", reason="PowerShell listing")
def test_ls_text_matches_powershell(tmp_path: Path) -> None:
    (tmp_path / "src").mkdir()
    (tmp_path / "notes.txt").write_text("abcd", encoding="utf-8")

    output = route(
        CLIArguments(
            command="ls",
            root=tmp_path,
            respect_gitignore=False,
        )
    )

    assert _content_lines(output) == _content_lines(
        _powershell_listing(tmp_path)
    )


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
