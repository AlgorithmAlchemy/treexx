"""Filesystem traversal and project inspection toolkit."""

from importlib.metadata import PackageNotFoundError, version

try:
    __version__ = version("treexx")
except PackageNotFoundError:
    __version__ = "0.1.0"
