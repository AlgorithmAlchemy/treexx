# src/treexx/core/traversal/walker.py

import os
from collections.abc import Iterator
from pathlib import Path

from treexx.core.filtering.engine import FilterEngine
from treexx.core.filtering.gitignore import DEFAULT_IGNORE_FILES
from treexx.core.traversal.models import EntryType, FileEntry


class FileWalker:
    def __init__(
        self,
        root: Path,
        respect_gitignore: bool = True,
        show_hidden: bool = False,
        ignore_files: tuple[str, ...] = DEFAULT_IGNORE_FILES,
    ) -> None:
        self.root = Path(os.path.abspath(root))
        self.filter_engine = FilterEngine(
            root=self.root,
            respect_gitignore=respect_gitignore,
            show_hidden=show_hidden,
            ignore_files=ignore_files,
        )

    def walk(self) -> Iterator[FileEntry]:
        if not self.root.is_dir():
            return

        yield from self._walk(self.root)

    def list_directory(self) -> Iterator[FileEntry]:
        if not self.root.exists():
            message = f"Path does not exist: {self.root}"
            raise FileNotFoundError(message)

        if self.root.is_symlink():
            yield self._single_entry(EntryType.SYMLINK)
            return

        if self.root.is_dir():
            yield from self._scan(self.root)
            return

        yield self._single_entry(EntryType.FILE)

    def _single_entry(self, kind: EntryType) -> FileEntry:
        return FileEntry(
            path=self.root,
            relative_path=Path(self.root.name),
            kind=kind,
        )

    def _walk(self, directory: Path) -> Iterator[FileEntry]:
        for file_entry in self._scan(directory):
            yield file_entry

            if file_entry.kind is EntryType.DIRECTORY:
                yield from self._walk(file_entry.path)

    def _scan(self, directory: Path) -> Iterator[FileEntry]:
        try:
            with os.scandir(directory) as entries:
                scanned_entries = []

                for entry in entries:
                    try:
                        is_symlink = entry.is_symlink()
                        is_dir = (
                            False
                            if is_symlink
                            else entry.is_dir(
                                follow_symlinks=False,
                            )
                        )
                    except OSError:
                        continue

                    scanned_entries.append((entry, is_symlink, is_dir))

        except OSError:
            return

        sorted_entries = sorted(
            scanned_entries,
            key=lambda item: (
                not item[2],
                item[0].name.casefold(),
                item[0].name,
            ),
        )

        for entry, is_symlink, is_dir in sorted_entries:
            path = Path(entry.path)
            relative_path = path.relative_to(self.root)

            if not self.filter_engine.should_include(
                path,
                is_dir=is_dir,
            ):
                continue

            if is_symlink:
                yield FileEntry(
                    path=path,
                    relative_path=relative_path,
                    kind=EntryType.SYMLINK,
                )
                continue

            if is_dir:
                yield FileEntry(
                    path=path,
                    relative_path=relative_path,
                    kind=EntryType.DIRECTORY,
                )
                continue

            yield FileEntry(
                path=path,
                relative_path=relative_path,
                kind=EntryType.FILE,
            )
