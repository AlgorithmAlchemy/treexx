"""End-to-end tests against seeded demo data."""

from pathlib import Path

import pytest

_PACKAGE = Path(__file__).resolve().parent


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    for item in items:
        try:
            Path(item.path).resolve().relative_to(_PACKAGE)
        except ValueError:
            continue
        item.add_marker(pytest.mark.e2e)
        item.add_marker(pytest.mark.seeded)
