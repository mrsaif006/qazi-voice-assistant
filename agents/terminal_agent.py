"""Terminal command agent."""

from __future__ import annotations

from agents.base import BaseAgent
from core.events import Action, ExecutionResult
from tools.shell import ShellTool


class TerminalAgent(BaseAgent):
    """Runs shell commands after permissions are reviewed upstream."""

    name = "terminal"

    def __init__(self) -> None:
        self.shell = ShellTool()

    def handle(self, action: Action) -> ExecutionResult:
        if action.action == "run":
            result = self.shell.run(str(action.args.get("command") or ""))
            return ExecutionResult(result.returncode == 0, result.output)
        return self.unsupported(action)
