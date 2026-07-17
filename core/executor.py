"""Central executor that dispatches planned actions to agents."""

from __future__ import annotations

from typing import Protocol

from tools import system as sys_tools
from tools.youtube import yt_first_video, open_youtube, music_ctl, play_screen
from tools.player import player_ctl
from tools.netflix import netflix_play
from tools.whatsapp import whatsapp_send
from core.speech import speak, listen
from config import Settings
from core.events import Action, ExecutionResult, Plan
from agents.assistant_agent import AssistantAgent
from agents.browser_agent import BrowserAgent
from agents.youtube_agent import YouTubeAgent
from agents.whatsapp_agent import WhatsAppAgent
from agents.spotify_agent import SpotifyAgent
from agents.netflix_agent import NetflixAgent
from agents.vscode_agent import VSCodeAgent
from agents.terminal_agent import TerminalAgent
from agents.filesystem_agent import FilesystemAgent
from agents.email_agent import EmailAgent
from agents.calendar_agent import CalendarAgent
from agents.system_agent import SystemAgent
from agents.vision_agent import VisionAgent


class Agent(Protocol):
    """Protocol implemented by all capability agents."""

    name: str

    def handle(self, action: Action) -> ExecutionResult:
        """Execute a single action."""


class AgentExecutor:
    """Executes a typed plan by routing each step to a registered agent."""

    def __init__(self, agents: list[Agent]) -> None:
        self.agents = {agent.name: agent for agent in agents}

    def execute(self, plan: Plan) -> ExecutionResult:
        """Execute plan steps in order and stop on the first failure."""
        message = ""
        for step in plan.steps:
            agent = self.agents.get(step.agent)
            if not agent:
                return ExecutionResult(False, f"{step.agent} agent registered nahi hai.")
            result = agent.handle(step)
            if result.message:
                message = result.message
            if not result.ok:
                return result
        return ExecutionResult(True, message)


def build_default_executor(settings: Settings) -> AgentExecutor:
    """Create the production agent registry."""
    return AgentExecutor(
        [
            AssistantAgent(),
            BrowserAgent(settings.browser),
            YouTubeAgent(),
            WhatsAppAgent(),
            SpotifyAgent(),
            NetflixAgent(),
            VSCodeAgent(settings.projects),
            TerminalAgent(),
            FilesystemAgent(settings.projects),
            EmailAgent(),
            CalendarAgent(),
            SystemAgent(settings.projects),
            VisionAgent(),
        ]
    )


def confirm() -> bool:
    """Ask user for confirmation before dangerous actions."""
    speak("pakka karna hai? haan ya nahi bolo")
    ans = listen(timeout=6, phrase_limit=4) or ""
    return any(w in ans.lower() for w in ["haan", "yes", "pakka", "kar do", "theek"])


def execute(action: str, arg: str) -> str | None:
    """Route action → arg to the correct tool handler. Returns error string or None on success."""
    if action == "open_app":
        return sys_tools.handle_open_app(arg)
    if action == "open_url":
        return sys_tools.handle_open_url(arg)
    if action == "open_project":
        return sys_tools.handle_open_project(arg)
    if action == "play_music":
        open_youtube(yt_first_video(arg))
        return None
    if action == "music_ctl":
        return music_ctl(arg.lower().strip())
    if action == "player_ctl":
        return player_ctl(arg.lower().strip())
    if action == "netflix":
        return netflix_play(arg)
    if action == "play_screen":
        return play_screen(arg)
    if action == "whatsapp":
        return whatsapp_send(arg)
    if action == "search":
        return sys_tools.handle_search(arg)
    if action == "volume_up":
        return sys_tools.handle_volume_up(arg)
    if action == "volume_down":
        return sys_tools.handle_volume_down(arg)
    if action == "mute":
        return sys_tools.handle_mute(arg)
    if action == "applescript":
        return sys_tools.handle_applescript(arg)
    if action == "shell":
        return sys_tools.handle_shell(arg)
    if action == "chat":
        return sys_tools.handle_chat(arg)
    return None
