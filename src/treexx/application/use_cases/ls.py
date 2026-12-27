# src/treexx/application/use_cases/ls.py

from collections.abc import Iterator
from dataclasses import replace
from datetime import datetime

from treexx.application.dto.query import ListQuery
from treexx.core.traversal.models import EntryType, FileEntry
from treexx.core.traversal.walker import FileWalker

_ARCHIVE = 0x20
_READONLY = 0x01
_HIDDEN = 0x02
_SYSTEM = 0x04
_DIRECTORY = 0x10
_REPARSE_POINT = 0x400


class LsUseCase:
    @staticmethod
    def execute(query: ListQuery) -> Iterator[FileEntry]:
        walker = FileWalker(
            root=query.root,
            respect_gitignore=query.respect_gitignore,
            ignore_files=query.ignore_files,
            show_hidden=query.show_hidden,
        )

        for file_entry in walker.list_directory():
            yield _with_metadata(file_entry)


def _with_metadata(file_entry: FileEntry) -> FileEntry:
    try:
        info = file_entry.path.stat(follow_symlinks=False)
    except OSError:
        return file_entry

    modified_at = datetime.fromtimestamp(info.st_mtime)
    attributes = getattr(info, "st_file_attributes", 0)
    size = None if file_entry.kind is EntryType.DIRECTORY else info.st_size

    return replace(
        file_entry,
        size=size,
        modified_at=modified_at,
        mode=_mode(file_entry.kind, attributes),
    )


def _mode(kind: EntryType, attributes: int) -> str:
    directory = kind is EntryType.DIRECTORY or bool(attributes & _DIRECTORY)
    reparse = kind is EntryType.SYMLINK or bool(attributes & _REPARSE_POINT)
    flags = (
        ("d" if directory else "-"),
        ("a" if attributes & _ARCHIVE else "-"),
        ("r" if attributes & _READONLY else "-"),
        ("h" if attributes & _HIDDEN else "-"),
        ("s" if attributes & _SYSTEM else "-"),
        ("l" if reparse else "-"),
    )
    return "".join(flags)
