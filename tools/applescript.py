"""AppleScript execution helper."""

from __future__ import annotations

import subprocess


class AppleScriptTool:
    """Runs AppleScript with timeout and captured output."""

    def run(self, script: str, timeout: int = 30) -> subprocess.CompletedProcess[str]:
        """Execute AppleScript through osascript."""
        return subprocess.run(["osascript", "-e", script], capture_output=True, text=True, timeout=timeout)
