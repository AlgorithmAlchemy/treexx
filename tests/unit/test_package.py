# tests/unit/test_package.py

import importlib
import runpy
import sys

import pytest


def test_package_version_fallback(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from importlib import metadata

    installed = metadata.version

    def boom(name: str) -> str:
        raise metadata.PackageNotFoundError(name)

    monkeypatch.setattr("importlib.metadata.version", boom)
    sys.modules.pop("treexx", None)
    try:
        import treexx

        assert treexx.__version__ == "0.1.0"
    finally:
        looked_up: list[str] = []

        def tracking(name: str) -> str:
            looked_up.append(name)
            return installed(name)

        monkeypatch.setattr("importlib.metadata.version", tracking)
        sys.modules.pop("treexx", None)
        restored = importlib.import_module("treexx")

    assert looked_up == ["treexx"]
    assert restored.__version__ == installed("treexx")


def test_package_version_matches_installed_metadata() -> None:
    from importlib.metadata import version

    import treexx

    assert treexx.__version__ == version("treexx")


def test_package_entrypoint(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(sys, "argv", ["treexx", "--help"])

    with pytest.raises(SystemExit) as caught:
        runpy.run_module("treexx", run_name="__main__")

    assert caught.value.code == 0
