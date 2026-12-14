"""Unit tests: isolated package behavior without external services."""

import os
from collections.abc import Callable
from pathlib import Path

import pytest

_PACKAGE = Path(__file__).resolve().parent
_FILE_ATTRIBUTE_HIDDEN = 0x02


def mark_hidden(path: Path) -> None:
    if os.name != "nt":
        return

    import ctypes

    hidden = ctypes.windll.kernel32.SetFileAttributesW(
        str(path),
        _FILE_ATTRIBUTE_HIDDEN,
    )
    if not hidden:
        raise OSError(f"cannot hide {path}")


@pytest.fixture
def hide() -> Callable[[Path], None]:
    return mark_hidden


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    for item in items:
        try:
            Path(item.path).resolve().relative_to(_PACKAGE)
        except ValueError:
            continue
        item.add_marker(pytest.mark.unit)
