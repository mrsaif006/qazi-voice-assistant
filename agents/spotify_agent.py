"""Spotify agent placeholder with explicit unsupported responses."""

from __future__ import annotations

from agents.base import BaseAgent
from core.events import Action, ExecutionResult


class SpotifyAgent(BaseAgent):
    """Future Spotify automation boundary."""

    name = "spotify"

    def handle(self, action: Action) -> ExecutionResult:
        return self.unsupported(action)
