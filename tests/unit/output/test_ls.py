# tests/unit/output/test_ls.py

import os
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from treexx.core.traversal.models import EntryType, FileEntry
from treexx.output import ls as ls_output
from treexx.output.ls import LsFormatter

_SAMPLE_TIME = datetime(2026, 12, 13, 21, 10)
_COLUMN_HEADER = (
    "Mode                 LastWriteTime         Length Name\n"
    "----                 -------------         ------ ----"
)
_EMPTY_ROW = "------                                            notes.txt"
_FALLBACK_FILE_ROW = (
    "-a----        13.12.2026     21:10              4 notes.txt"
)
_FALLBACK_DIR_ROW = (
    "d-----        13.12.2026     21:10                src"
)
_MORNING_ROW = (
    "------ 2026-26-02-2-01-1  00-0-12-12-03-3-04-4 am"
    "              1 notes.txt"
)
_AFTERNOON_ROW = (
    "------ 2026-26-04-4-03-3  15-15-03-3-05-5-06-6 pm"
    "              2 later.txt"
)


def _file(
    name: str = "notes.txt",
    *,
    kind: EntryType = EntryType.FILE,
    size: int | None = None,
    mode: str | None = None,
    modified_at: datetime | None = None,
) -> FileEntry:
    return FileEntry(
        path=Path(name),
        relative_path=Path(name),
        kind=kind,
        size=size,
        modified_at=modified_at,
        mode=mode,
    )


def _sample_row() -> FileEntry:
    return _file(
        size=4,
        mode="-a----",
        modified_at=_SAMPLE_TIME,
    )


def test_ls_formatter_renders_a_row_without_metadata() -> None:
    output = LsFormatter().render([_file()])

    assert output == f"{_COLUMN_HEADER}\n{_EMPTY_ROW}"


def test_ls_formatter_prints_size_and_leaves_directory_length_blank(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(ls_output, "_windows_kernel32", lambda: None)
    notes = _sample_row()
    directory = _file(
        "src",
        kind=EntryType.DIRECTORY,
        mode="d-----",
        modified_at=_SAMPLE_TIME,
    )

    output = LsFormatter().render([notes, directory])

    assert output == (
        f"{_COLUMN_HEADER}\n{_FALLBACK_FILE_ROW}\n{_FALLBACK_DIR_ROW}"
    )


def test_ls_formatter_heading_uses_the_directory(tmp_path: Path) -> None:
    output = LsFormatter(root=tmp_path).render([])
    prefix, separator, path = output.splitlines()[0].partition(": ")

    assert separator == ": "
    assert path == str(tmp_path.resolve())
    assert prefix.startswith("    ")
    assert prefix.strip()


def test_ls_formatter_heading_for_a_file_uses_its_parent(
    tmp_path: Path,
) -> None:
    notes = tmp_path / "notes.txt"
    notes.write_text("n", encoding="utf-8")

    output = LsFormatter(root=notes).render([])
    prefix, separator, path = output.splitlines()[0].partition(": ")

    assert separator == ": "
    assert path == str(tmp_path.resolve())
    assert prefix.startswith("    ")


@pytest.mark.parametrize(
    ("language", "word"),
    [
        (0x04, "\u76ee\u5f55"),
        (0x07, "Verzeichnis"),
        (0x09, "Directory"),
        (0x0A, "Directorio"),
        (0x0C, "R\u00e9pertoire"),
        (0x11, "\u30c7\u30a3\u30ec\u30af\u30c8\u30ea"),
        (0x19, "\u041a\u0430\u0442\u0430\u043b\u043e\u0433"),
        (0x99, "Directory"),
    ],
)
def test_directory_word_follows_the_ui_language(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    language: int,
    word: str,
) -> None:
    def kernel32() -> SimpleNamespace:
        return SimpleNamespace(
            GetUserDefaultUILanguage=lambda: language,
        )

    monkeypatch.setattr(ls_output, "_windows_kernel32", kernel32)
    heading = LsFormatter(root=tmp_path).render([]).splitlines()[0]

    assert heading.startswith(f"    {word}: ")


def test_locale_pictures_format_every_date_and_time_token(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    pictures = {
        0x1F: "yyyy-yy-dd-d-MM-M",
        0x79: "HH-H-hh-h-mm-m-ss-s tt",
        0x28: "am",
        0x29: "pm",
    }

    def get_locale_info(
        locale: int,
        info_type: int,
        buffer: Any,
        length: int,
    ) -> int:
        text = pictures[info_type]
        if buffer is None:
            return len(text) + 1
        buffer.value = text
        return len(text) + 1

    monkeypatch.setattr(
        ls_output,
        "_windows_kernel32",
        lambda: SimpleNamespace(GetLocaleInfoW=get_locale_info),
    )
    morning = _file(modified_at=datetime(2026, 1, 2, 0, 3, 4), size=1)
    afternoon = _file(
        "later.txt",
        modified_at=datetime(2026, 3, 4, 15, 5, 6),
        size=2,
    )

    output = LsFormatter().render([morning, afternoon])

    assert output == (
        f"{_COLUMN_HEADER}\n{_MORNING_ROW}\n{_AFTERNOON_ROW}"
    )


def test_missing_kernel32_uses_english_date_fallback(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    monkeypatch.setattr(ls_output, "ctypes", SimpleNamespace())

    output = LsFormatter(root=tmp_path).render([_sample_row()])

    _assert_english_fallback(output, tmp_path)


def test_empty_locale_picture_uses_english_date_fallback(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    kernel32 = SimpleNamespace(
        GetUserDefaultUILanguage=lambda: 0x09,
        GetLocaleInfoW=lambda *args: 0,
    )
    monkeypatch.setattr(ls_output, "_windows_kernel32", lambda: kernel32)

    output = LsFormatter(root=tmp_path).render([_sample_row()])

    _assert_english_fallback(output, tmp_path)


def test_locale_write_failure_uses_english_date_fallback(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    def get_locale_info(
        locale: int,
        info_type: int,
        buffer: Any,
        length: int,
    ) -> int:
        if buffer is None:
            return 8
        return 0

    monkeypatch.setattr(
        ls_output,
        "_windows_kernel32",
        lambda: SimpleNamespace(
            GetUserDefaultUILanguage=lambda: 0x09,
            GetLocaleInfoW=get_locale_info,
        ),
    )

    output = LsFormatter(root=tmp_path).render([_sample_row()])

    _assert_english_fallback(output, tmp_path)


@pytest.mark.skipif(os.name != "nt", reason="Windows locale API")
def test_ls_formatter_uses_the_user_locale(tmp_path: Path) -> None:
    output = LsFormatter(root=tmp_path).render([_sample_row()])
    prefix, separator, path = output.splitlines()[0].partition(": ")
    row = output.splitlines()[-1]
    length_column = row[: -len(" notes.txt")][-14:]

    assert separator == ": "
    assert path == str(tmp_path.resolve())
    assert prefix.startswith("    ")
    assert row[:7] == "-a---- "
    assert row.endswith(" notes.txt")
    assert length_column == f"{4:>14}"


def _assert_english_fallback(output: str, root: Path) -> None:
    lines = output.splitlines()

    assert lines[0] == f"    Directory: {root.resolve()}"
    assert lines[1] == ""
    assert "\n".join(lines[2:4]) == _COLUMN_HEADER
    assert lines[4] == _FALLBACK_FILE_ROW
