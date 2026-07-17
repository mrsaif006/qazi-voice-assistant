"""Email agent placeholder for future provider integrations."""

from __future__ import annotations

from agents.base import BaseAgent
from core.events import Action, ExecutionResult


class EmailAgent(BaseAgent):
    """Future email automation boundary."""

    name = "email"

    def handle(self, action: Action) -> ExecutionResult:
        return self.unsupported(action)
