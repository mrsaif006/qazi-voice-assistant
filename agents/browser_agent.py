"""Browser agent for websites, search, reading, and page actions."""

from __future__ import annotations

from config import BrowserConfig
from core.events import Action, ExecutionResult
from agents.base import BaseAgent
from tools.browser import BrowserTool
from tools.player import player_ctl


class BrowserAgent(BaseAgent):
    """Owns browser automation as a capability boundary."""

    name = "browser"

    def __init__(self, config: BrowserConfig) -> None:
        self.browser = BrowserTool(config)

    def handle(self, action: Action) -> ExecutionResult:
        if action.action == "open_url":
            self.browser.open_url(str(action.args.get("url") or ""))
            return ExecutionResult(True)
        if action.action == "search":
            self.browser.search(str(action.args.get("query") or ""))
            return ExecutionResult(True)
        if action.action == "read_page":
            text = self.browser.read_page()
            return ExecutionResult(True, text[:700])
        if action.action == "click":
            self.browser.click(str(action.args.get("selector") or ""))
            return ExecutionResult(True)
        if action.action == "player_control":
            error = player_ctl(str(action.args.get("command") or "").lower().strip())
            return ExecutionResult(error is None, error or "")
        return self.unsupported(action)
