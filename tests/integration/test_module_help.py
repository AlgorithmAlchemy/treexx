# tests/integration/test_module_help.py

import subprocess
import sys


def test_python_module_help() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "treexx", "--help"],
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "tree" in result.stdout
    assert "ls" in result.stdout
    assert "find" in result.stdout
    assert "du" in result.stdout
