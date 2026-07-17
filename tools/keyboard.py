"""Keyboard automation helpers."""

from __future__ import annotations

from tools.system import osa


class KeyboardTool:
    """Sends simple key strokes through System Events."""

    def press(self, key: str) -> None:
        """Press a key by name."""
        osa(f'tell application "System Events" to key code {key}')

    def type_text(self, text: str) -> None:
        """Type text through System Events."""
        escaped = text.replace('"', '\\"')
        osa(f'tell application "System Events" to keystroke "{escaped}"')
