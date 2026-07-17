"""Assistant agent for conversational turns and clarifying questions."""

from __future__ import annotations

from agents.base import BaseAgent
from core.events import Action, ExecutionResult


class AssistantAgent(BaseAgent):
    """Handles responses that do not need desktop automation."""

    name = "assistant"

    def handle(self, action: Action) -> ExecutionResult:
        """Return chat text without touching the operating system."""
        if action.action != "chat":
            return self.unsupported(action)

        text = str(
            action.args.get("text")
            or action.args.get("message")
            or action.args.get("response")
            or ""
        ).strip()
        return ExecutionResult(True, text)
