"""One console for every module, and the switch that keeps stdout for data.

A person at a terminal gets the formatted view on stdout. A program reading
stdout (a pipe, or `--json`) gets the data alone, and the human-facing text
moves to stderr so progress is still visible without corrupting the data.
"""

from __future__ import annotations

import os
import sys

from rich.console import Console

console = Console()


def use_plain(flag: bool | None) -> bool:
    """Plain output: `--plain/--no-plain` wins, then NO_COLOR, then "stdout is not a terminal"."""
    if flag is not None:
        return flag
    if os.environ.get("NO_COLOR"):
        return True
    return not sys.stdout.isatty()


def configure(*, to_stderr: bool, plain: bool) -> None:
    """Point the shared console at stdout or stderr, with or without styling.

    Every module imported `console` by name, so it is re-initialised in place
    instead of replaced.
    """
    console.__init__(
        stderr=to_stderr,
        no_color=plain or None,
        color_system=None if plain else "auto",
        highlight=not plain,
    )
