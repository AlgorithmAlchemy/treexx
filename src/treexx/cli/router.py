# src/treexx/cli/router.py

from pathlib import Path

from treexx.application.dto.query import (
    DiskUsageQuery,
    FindQuery,
    ListQuery,
    TreeQuery,
)
from treexx.application.use_cases.du import DiskUsageUseCase
from treexx.application.use_cases.find import FindUseCase
from treexx.application.use_cases.ls import LsUseCase
from treexx.application.use_cases.tree import TreeUseCase
from treexx.cli.args import CLIArguments
from treexx.core.filtering.gitignore import KNOWN_IGNORE_FILES
from treexx.output.grep import GrepFormatter
from treexx.output.json import JsonFormatter
from treexx.output.ls import LsFormatter
from treexx.output.tree import TreeFormatter


def route(arguments: CLIArguments) -> str:
    if arguments.list_ignore_files:
        return "\n".join(
            name
            for name in KNOWN_IGNORE_FILES
            if (arguments.root / name).is_file()
        )
    if arguments.command == "tree":
        tree_query = TreeQuery(
            root=arguments.root,
            show_all=arguments.show_files,
            show_hidden=arguments.show_hidden,
            respect_gitignore=arguments.respect_gitignore,
            ignore_files=arguments.ignore_files,
        )
        tree_entries = TreeUseCase().execute(tree_query)

        tree_formatter = (
            JsonFormatter()
            if arguments.output_format == "json"
            else TreeFormatter(
                root_name=_root_label(arguments.root),
            )
        )

        return tree_formatter.render(tree_entries)

    if arguments.command == "ls":
        list_query = ListQuery(
            root=arguments.root,
            show_hidden=True,
            respect_gitignore=arguments.respect_gitignore,
            ignore_files=arguments.ignore_files,
        )
        list_entries = LsUseCase().execute(list_query)

        list_formatter = (
            JsonFormatter()
            if arguments.output_format == "json"
            else LsFormatter(root=arguments.root)
        )

        return list_formatter.render(list_entries)

    if arguments.command == "find":
        find_query = FindQuery(
            root=arguments.root,
            pattern=arguments.pattern or "*",
            show_hidden=arguments.show_hidden,
            respect_gitignore=arguments.respect_gitignore,
            ignore_files=arguments.ignore_files,
        )
        find_entries = FindUseCase().execute(find_query)

        find_formatter = (
            JsonFormatter()
            if arguments.output_format == "json"
            else GrepFormatter()
        )

        return find_formatter.render(find_entries)

    if arguments.command == "du":
        usage_query = DiskUsageQuery(
            root=arguments.root,
            show_hidden=arguments.show_hidden,
            respect_gitignore=arguments.respect_gitignore,
            ignore_files=arguments.ignore_files,
        )
        total_size = DiskUsageUseCase.execute(usage_query)

        return _format_size(total_size)

    raise ValueError(f"Unsupported command: {arguments.command}")


def _root_label(root: Path) -> str:
    resolved = root.expanduser().resolve()
    if resolved.name:
        return resolved.name

    anchor = resolved.anchor.rstrip("\\/")
    if anchor:
        return anchor

    return str(resolved)


def _format_size(size: int) -> str:
    units = ("B", "KB", "MB", "GB", "TB")
    value = float(size)

    for unit in units:
        if value < 1024 or unit == units[-1]:
            return f"{value:.2f} {unit}"
        value /= 1024

    return f"{value:.2f} TB"
