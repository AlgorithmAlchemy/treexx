import os
import stat
import sys
import unicodedata
from pathlib import Path

import pytest

from treexx.core.traversal.models import EntryType
from treexx.core.traversal.walker import FileWalker


def test_unicode_names_and_nested_ignore_rules(tmp_path: Path) -> None:
    directory = tmp_path / "café"
    directory.mkdir()
    (directory / "keep.txt").write_text("ok", encoding="utf-8")
    (directory / "skip.log").write_text("skip", encoding="utf-8")
    (directory / ".gitignore").write_text("*.log\n", encoding="utf-8")
    entries = list(FileWalker(tmp_path).walk())
    paths = [
        unicodedata.normalize("NFC", entry.relative_path.as_posix())
        for entry in entries
        if entry.name != ".gitignore"
    ]
    assert paths == ["café", "café/keep.txt"]


@pytest.mark.skipif(sys.platform != "darwin", reason="Requires macOS")
def test_macos_directory_listing_preserves_file_contents(
    tmp_path: Path,
) -> None:
    path = tmp_path / "résumé.txt"
    path.write_text("macOS", encoding="utf-8")
    entry = next(FileWalker(tmp_path).list_directory())
    assert entry.kind is EntryType.FILE
    assert entry.path.read_text(encoding="utf-8") == "macOS"


@pytest.mark.skipif(sys.platform != "linux", reason="Requires Linux")
def test_linux_file_metadata_is_available(tmp_path: Path) -> None:
    path = tmp_path / "data.bin"
    path.write_bytes(b"linux")
    path.chmod(stat.S_IRUSR | stat.S_IWUSR)
    entry = next(FileWalker(tmp_path).list_directory())
    assert entry.kind is EntryType.FILE
    assert entry.path.stat().st_size == 5
    assert stat.S_IMODE(os.stat(entry.path).st_mode) == 0o600


@pytest.mark.skipif(sys.platform != "android", reason="Requires Android")
def test_android_app_directory_traversal(tmp_path: Path) -> None:
    directory = tmp_path / "app"
    directory.mkdir()
    (directory / "data.txt").write_text("android", encoding="utf-8")
    entries = list(FileWalker(tmp_path).walk())
    assert [entry.relative_path.as_posix() for entry in entries] == [
        "app",
        "app/data.txt",
    ]
