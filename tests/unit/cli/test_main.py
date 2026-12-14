# tests/unit/cli/test_main.py

import runpy
import sys
from pathlib import Path

import pytest

from treexx.cli import main as cli_main
from treexx.cli.args import CLIArguments


def test_main_prints_output(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setattr(
        cli_main,
        "parse_args",
        lambda: CLIArguments(
            command="du",
            root=tmp_path,
            respect_gitignore=False,
        ),
    )

    assert cli_main.main() == 0
    assert capsys.readouterr().out == "0.00 B\n"


def test_main_prints_value_errors(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    def boom() -> CLIArguments:
        raise ValueError("bad command")

    monkeypatch.setattr(cli_main, "parse_args", boom)

    assert cli_main.main() == 1
    assert capsys.readouterr().err == "treexx: error: bad command\n"


def test_main_prints_os_errors(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    def boom() -> CLIArguments:
        raise OSError("disk unavailable")

    monkeypatch.setattr(cli_main, "parse_args", boom)

    assert cli_main.main() == 1
    assert capsys.readouterr().err == "treexx: error: disk unavailable\n"


def test_main_skips_empty_output(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setattr(
        cli_main,
        "parse_args",
        lambda: CLIArguments(
            command="find",
            root=tmp_path,
            pattern="missing",
            respect_gitignore=False,
        ),
    )

    assert cli_main.main() == 0
    assert capsys.readouterr().out == ""


def test_cli_module_entrypoint(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(sys, "argv", ["treex", "--help"])

    with pytest.raises(SystemExit) as caught:
        runpy.run_path(
            str(Path(cli_main.__file__).resolve()),
            run_name="__main__",
        )

    assert caught.value.code == 0
