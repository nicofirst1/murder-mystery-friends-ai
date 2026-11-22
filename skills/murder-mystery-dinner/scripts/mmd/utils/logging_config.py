"""Minimal logger shim so the vendored packager runs without the original logging setup."""

import sys
from typing import Any


class AgentLogger:
    """Prints progress lines to stderr; accepts and ignores the original's state argument."""

    def __init__(self, name: str = "", state: Any = None) -> None:
        self.name = name

    def info(self, message: str) -> None:
        print(message, file=sys.stderr)

    def warning(self, message: str) -> None:
        print(f"WARNING: {message}", file=sys.stderr)

    def error(self, message: str) -> None:
        print(f"ERROR: {message}", file=sys.stderr)

    def debug(self, message: str) -> None:  # noqa: D102
        pass
