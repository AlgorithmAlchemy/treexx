# src/treexx/cli/args.py

import argparse
import sys
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from treexx.core.filtering.gitignore import (
    DEFAULT_IGNORE_FILES,
    KNOWN_IGNORE_FILES,
)


@dataclass(frozen=True, slots=True)
class CLIArguments:
    command: str
    root: Path
    pattern: str | None = None
    show_files: bool = False
    show_hidden: bool = False
    respect_gitignore: bool = True
    output_format: str = "text"
    ignore_files: tuple[str, ...] = DEFAULT_IGNORE_FILES
    list_ignore_files: bool = False


def _add_common_arguments(
    parser: argparse.ArgumentParser,
) -> None:
    parser.add_argument(
        "root",
        nargs="?",
        type=Path,
        default=Path.cwd(),
        help="Root directory",
    )
    parser.add_argument(
        "--hidden",
        action="store_true",
        help="Include hidden and system entries",
    )
    parser.add_argument(
        "--no-ignore",
        action="store_true",
        help="Do not apply ignore files",
    )
    parser.add_argument(
        "--ignore-file",
        action="append",
        metavar="NAME",
        help="Replace .gitignore; repeat to combine files. Common names: "
        + ", ".join(KNOWN_IGNORE_FILES),
    )
    parser.add_argument(
        "--list-ignore-files",
        action="store_true",
        help="List known ignore files present in the root directory",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output results as JSON",
    )


_COMMANDS = {"tree", "ls", "find", "du"}

_SLASH_FLAGS = {
    "f": "--files",
    "files": "--files",
    "json": "--json",
    "hidden": "--hidden",
    "no-ignore": "--no-ignore",
}


def _normalize_slash_flag(argument: str) -> str:
    if len(argument) < 2 or not argument.startswith("/"):
        return argument

    if argument.startswith("//"):
        return argument

    mapped = _SLASH_FLAGS.get(argument[1:].casefold())
    if mapped is None:
        return argument

    return mapped


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="treex",
        description="Filesystem traversal toolkit",
    )

    subparsers = parser.add_subparsers(
        dest="command",
        required=True,
    )

    tree_parser = subparsers.add_parser(
        "tree",
        help="Display directory tree",
    )
    _add_common_arguments(tree_parser)
    tree_parser.add_argument(
        "-f",
        "--files",
        action="store_true",
        help="Include files in the tree",
    )

    ls_parser = subparsers.add_parser(
        "ls",
        help="List directory contents",
    )
    _add_common_arguments(ls_parser)

    find_parser = subparsers.add_parser(
        "find",
        help="Find files and directories by name",
    )
    find_parser.add_argument(
        "pattern",
        nargs="?",
        default="*",
        help="Name pattern to match",
    )
    _add_common_arguments(find_parser)

    du_parser = subparsers.add_parser(
        "du",
        help="Calculate directory size",
    )
    _add_common_arguments(du_parser)

    return parser


def parse_args(
    argv: Sequence[str] | None = None,
) -> CLIArguments:
    arguments = list(sys.argv[1:] if argv is None else argv)

    if not arguments:
        arguments = ["tree"]
    elif arguments[0] in {"-h", "--help"}:
        pass
    elif arguments[0] not in _COMMANDS:
        arguments.insert(0, "tree")

    arguments = [_normalize_slash_flag(argument) for argument in arguments]

    namespace = build_parser().parse_args(arguments)

    return CLIArguments(
        command=namespace.command,
        root=namespace.root,
        pattern=getattr(namespace, "pattern", None),
        show_files=getattr(namespace, "files", False),
        show_hidden=namespace.hidden,
        respect_gitignore=not namespace.no_ignore,
        output_format=("json" if namespace.json else "text"),
        ignore_files=tuple(namespace.ignore_file or DEFAULT_IGNORE_FILES),
        list_ignore_files=namespace.list_ignore_files,
    )
