"""VS Code project agent."""

from __future__ import annotations

from agents.base import BaseAgent
from core.events import Action, ExecutionResult
from tools.shell import ShellTool


class VSCodeAgent(BaseAgent):
    """Opens configured projects in VS Code."""

    name = "vscode"

    def __init__(self, projects: dict[str, str]) -> None:
        self.projects = projects
        self.shell = ShellTool()

    def handle(self, action: Action) -> ExecutionResult:
        if action.action == "open_project":
            project = self.projects.get(str(action.args.get("name") or "").lower())
            if not project:
                return ExecutionResult(False, "project nahi mila.")
            result = self.shell.run(["open", "-a", "Visual Studio Code", project])
            return ExecutionResult(result.returncode == 0, result.output)
        return self.unsupported(action)
