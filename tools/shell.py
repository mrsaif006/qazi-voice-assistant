"""Shell execution helpers."""

from __future__ import annotations

import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence


@dataclass(frozen=True)
class ShellResult:
    """Normalized shell command result."""

    returncode: int
    output: str


class ShellTool:
    """Runs commands without exposing shell execution to the LLM directly."""

    def run(self, command: str | Sequence[str], cwd: Path | None = None, timeout: int = 30) -> ShellResult:
        """Run a command and capture a short output string."""
        try:
            if isinstance(command, str):
                completed = subprocess.run(command, shell=True, cwd=cwd, capture_output=True, text=True, timeout=timeout)
            else:
                completed = subprocess.run(list(command), cwd=cwd, capture_output=True, text=True, timeout=timeout)
            output = (completed.stdout or completed.stderr).strip()
            return ShellResult(completed.returncode, output[:1000])
        except subprocess.TimeoutExpired:
            return ShellResult(124, "command atak gayi.")
