"""Vision agent for future screenshot, OCR, and UI understanding."""

from __future__ import annotations

from agents.base import BaseAgent
from core.events import Action, ExecutionResult
from tools.screen import ScreenTool


class VisionAgent(BaseAgent):
    """Captures screen context for future OCR and UI detection."""

    name = "vision"

    def __init__(self) -> None:
        self.screen = ScreenTool()

    def handle(self, action: Action) -> ExecutionResult:
        if action.action == "screenshot":
            path = self.screen.capture(str(action.args.get("path") or ""))
            return ExecutionResult(True, str(path))
        return self.unsupported(action)
