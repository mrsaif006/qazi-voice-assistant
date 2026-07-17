"""Screen capture helpers."""

from __future__ import annotations

import subprocess
from datetime import datetime
from pathlib import Path


class ScreenTool:
    """Captures screenshots for vision workflows."""

    def capture(self, path: str = "") -> Path:
        """Capture a screenshot and return the saved path."""
        target = Path(path).expanduser() if path else Path.home() / "Desktop" / f"qazi-{datetime.now():%Y%m%d-%H%M%S}.png"
        subprocess.run(["screencapture", str(target)], check=True, timeout=15)
        return target
