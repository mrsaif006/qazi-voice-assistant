"""Clipboard helpers for macOS."""

from __future__ import annotations

import subprocess


class ClipboardTool:
    """Reads and writes the macOS pasteboard."""

    def copy(self, text: str) -> None:
        """Copy text to the pasteboard."""
        subprocess.run(["pbcopy"], input=text, text=True, check=True)

    def paste(self) -> str:
        """Read text from the pasteboard."""
        return subprocess.run(["pbpaste"], capture_output=True, text=True, check=True).stdout
