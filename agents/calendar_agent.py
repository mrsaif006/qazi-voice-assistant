"""Calendar agent placeholder for future provider integrations."""

from __future__ import annotations

from agents.base import BaseAgent
from core.events import Action, ExecutionResult


class CalendarAgent(BaseAgent):
    """Future calendar automation boundary."""

    name = "calendar"

    def handle(self, action: Action) -> ExecutionResult:
        return self.unsupported(action)
