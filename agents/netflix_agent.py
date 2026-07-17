"""Netflix playback agent."""

from __future__ import annotations

from agents.base import BaseAgent
from core.events import Action, ExecutionResult
from tools.netflix import netflix_play


class NetflixAgent(BaseAgent):
    """Controls Netflix search and playback."""

    name = "netflix"

    def handle(self, action: Action) -> ExecutionResult:
        if action.action == "play":
            error = netflix_play(str(action.args.get("query") or ""))
            return ExecutionResult(error is None, error or "")
        return self.unsupported(action)
