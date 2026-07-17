"""YouTube-specific media agent."""

from __future__ import annotations

from agents.base import BaseAgent
from core.events import Action, ExecutionResult
from tools.youtube import music_ctl, open_youtube, play_screen, yt_first_video


class YouTubeAgent(BaseAgent):
    """Handles YouTube search, playback, and in-page controls."""

    name = "youtube"

    def handle(self, action: Action) -> ExecutionResult:
        if action.action == "play_music":
            open_youtube(yt_first_video(str(action.args.get("query") or "")))
            return ExecutionResult(True)
        if action.action == "control":
            error = music_ctl(str(action.args.get("command") or "").lower().strip())
            return ExecutionResult(error is None, error or "")
        if action.action == "play_screen":
            error = play_screen(str(action.args.get("index") or "1"))
            return ExecutionResult(error is None, error or "")
        return self.unsupported(action)
