"""macOS system control agent."""

from __future__ import annotations

from agents.base import BaseAgent
from core.events import Action, ExecutionResult
from tools import system as sys_tools


class SystemAgent(BaseAgent):
    """Controls macOS apps, volume, clipboard-facing system features, and scripts."""

    name = "system"

    def __init__(self, projects: dict[str, str]) -> None:
        self.projects = projects

    def handle(self, action: Action) -> ExecutionResult:
        handlers = {
            "open_app": lambda: sys_tools.handle_open_app(str(action.args.get("name") or "")),
            "volume_up": lambda: sys_tools.handle_volume_up(str(action.args.get("amount") or "")),
            "volume_down": lambda: sys_tools.handle_volume_down(str(action.args.get("amount") or "")),
            "mute": lambda: sys_tools.handle_mute(str(action.args.get("enabled") or "")),
            "applescript": lambda: sys_tools.handle_applescript(str(action.args.get("script") or "")),
            "screenshot": lambda: sys_tools.handle_screenshot(str(action.args.get("path") or "")),
        }
        handler = handlers.get(action.action)
        if not handler:
            return self.unsupported(action)
        error = handler()
        return ExecutionResult(error is None, error or "")
