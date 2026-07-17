"""Filesystem agent for project and file operations."""

from __future__ import annotations

from pathlib import Path

from agents.base import BaseAgent
from core.events import Action, ExecutionResult
from tools import system as sys_tools


class FilesystemAgent(BaseAgent):
    """Handles Finder-facing file and folder operations."""

    name = "filesystem"

    def __init__(self, projects: dict[str, str]) -> None:
        self.projects = projects

    def handle(self, action: Action) -> ExecutionResult:
        if action.action == "open_project":
            name = str(action.args.get("name") or "").lower()
            project = self.projects.get(name)
            if not project:
                return ExecutionResult(False, f"{name} project nahi mila.")
            return ExecutionResult(sys_tools.handle_open_project(name) is None)
        if action.action == "open_folder":
            path = Path(str(action.args.get("path") or "")).expanduser()
            if not path.exists():
                return ExecutionResult(False, f"{path} nahi mila.")
            sys_tools.open_path(path)
            return ExecutionResult(True)
        return self.unsupported(action)
