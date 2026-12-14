# tests/unit/output/test_base.py

import pytest

from treexx.output.base import OutputFormatter


def test_output_formatter_cannot_be_constructed() -> None:
    with pytest.raises(TypeError):
        OutputFormatter()  # type: ignore[abstract]
