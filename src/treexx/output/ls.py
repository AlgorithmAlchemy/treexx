# src/treexx/output/ls.py

import ctypes
from collections.abc import Iterable
from datetime import datetime
from pathlib import Path
from typing import Any

from treexx.core.traversal.models import FileEntry
from treexx.output.base import OutputFormatter

_MODE_WIDTH = 7
_TIME_WIDTH = 27
_LENGTH_WIDTH = 14
_LOCALE_USER_DEFAULT = 0x0400
_LOCALE_SSHORTDATE = 0x1F
_LOCALE_SSHORTTIME = 0x79
_LOCALE_AM = 0x28
_LOCALE_PM = 0x29

_DIRECTORY_WORDS = {
    0x04: "\u76ee\u5f55",
    0x07: "Verzeichnis",
    0x09: "Directory",
    0x0A: "Directorio",
    0x0C: "R\u00e9pertoire",
    0x11: "\u30c7\u30a3\u30ec\u30af\u30c8\u30ea",
    0x19: "\u041a\u0430\u0442\u0430\u043b\u043e\u0433",
}

_DATE_TOKENS = ("yyyy", "yy", "dd", "d", "MM", "M")
_TIME_TOKENS = ("tt", "HH", "H", "hh", "h", "mm", "m", "ss", "s")


class LsFormatter(OutputFormatter):
    def __init__(self, root: Path | None = None) -> None:
        self._root = root

    def render(self, entries: Iterable[FileEntry]) -> str:
        lines: list[str] = []

        if self._root is not None:
            lines.append(_directory_heading(self._root))
            lines.append("")

        lines.append(_column_heading())
        lines.append(_column_underline())

        for file_entry in entries:
            lines.append(_row(file_entry))

        return "\n".join(lines)


def _directory_heading(root: Path) -> str:
    resolved = root.expanduser().resolve()
    directory = resolved if resolved.is_dir() else resolved.parent
    return f"    {_directory_word()}: {directory}"


def _directory_word() -> str:
    kernel32 = _windows_kernel32()
    if kernel32 is None:
        return "Directory"

    language = kernel32.GetUserDefaultUILanguage()
    primary = int(language) & 0x3FF
    return _DIRECTORY_WORDS.get(primary, "Directory")


def _column_heading() -> str:
    return (
        f"{'Mode':<{_MODE_WIDTH}}"
        f"{'LastWriteTime':>{_TIME_WIDTH}} "
        f"{'Length':>{_LENGTH_WIDTH}} Name"
    )


def _column_underline() -> str:
    return (
        f"{'----':<{_MODE_WIDTH}}"
        f"{'-' * len('LastWriteTime'):>{_TIME_WIDTH}} "
        f"{'-' * len('Length'):>{_LENGTH_WIDTH}} ----"
    )


def _row(file_entry: FileEntry) -> str:
    mode = file_entry.mode or "------"
    written = ""
    if file_entry.modified_at is not None:
        written = _last_write_time(file_entry.modified_at)

    length = ""
    if file_entry.size is not None:
        length = str(file_entry.size)

    return (
        f"{mode:<{_MODE_WIDTH}}"
        f"{written:>{_TIME_WIDTH}} "
        f"{length:>{_LENGTH_WIDTH}} {file_entry.name}"
    )


def _last_write_time(moment: datetime) -> str:
    date_picture = _locale_picture(_LOCALE_SSHORTDATE)
    time_picture = _locale_picture(_LOCALE_SSHORTTIME)
    date_text = _format_picture(
        date_picture or "dd.MM.yyyy",
        _DATE_TOKENS,
        _date_values(moment),
    )
    time_text = _format_picture(
        time_picture or "H:mm",
        _TIME_TOKENS,
        _time_values(moment),
    )
    return f"{date_text:>10}  {time_text:>8}"


def _date_values(moment: datetime) -> dict[str, str]:
    return {
        "yyyy": f"{moment.year:04d}",
        "yy": f"{moment.year % 100:02d}",
        "dd": f"{moment.day:02d}",
        "d": str(moment.day),
        "MM": f"{moment.month:02d}",
        "M": str(moment.month),
    }


def _time_values(moment: datetime) -> dict[str, str]:
    hour12 = moment.hour % 12 or 12
    morning = _locale_picture(_LOCALE_AM) or "AM"
    evening = _locale_picture(_LOCALE_PM) or "PM"
    return {
        "tt": morning if moment.hour < 12 else evening,
        "HH": f"{moment.hour:02d}",
        "H": str(moment.hour),
        "hh": f"{hour12:02d}",
        "h": str(hour12),
        "mm": f"{moment.minute:02d}",
        "m": str(moment.minute),
        "ss": f"{moment.second:02d}",
        "s": str(moment.second),
    }


def _format_picture(
    picture: str,
    tokens: tuple[str, ...],
    values: dict[str, str],
) -> str:
    result: list[str] = []
    index = 0

    while index < len(picture):
        matched = False

        for token in tokens:
            if picture.startswith(token, index):
                result.append(values[token])
                index += len(token)
                matched = True
                break

        if matched:
            continue

        result.append(picture[index])
        index += 1

    return "".join(result)


def _windows_kernel32() -> Any | None:
    windll = getattr(ctypes, "windll", None)
    if windll is None:
        return None

    return getattr(windll, "kernel32", None)


def _locale_picture(info_type: int) -> str | None:
    kernel32 = _windows_kernel32()
    if kernel32 is None:
        return None

    get_locale_info = kernel32.GetLocaleInfoW
    get_locale_info.argtypes = [
        ctypes.c_uint,
        ctypes.c_uint,
        ctypes.c_wchar_p,
        ctypes.c_int,
    ]
    get_locale_info.restype = ctypes.c_int

    length = get_locale_info(
        _LOCALE_USER_DEFAULT,
        info_type,
        None,
        0,
    )
    if length <= 0:
        return None

    buffer = ctypes.create_unicode_buffer(length)
    written = get_locale_info(
        _LOCALE_USER_DEFAULT,
        info_type,
        buffer,
        length,
    )
    if written <= 0:
        return None

    return buffer.value
