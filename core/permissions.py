"""Permission checks for sensitive desktop operations."""

from __future__ import annotations

import shlex

from config import PermissionsConfig
from core.events import Action, PermissionDecision, Plan


class PermissionService:
    """Reviews planned actions before they touch the operating system."""

    def __init__(self, config: PermissionsConfig) -> None:
        self.config = config

    def review_plan(self, plan: Plan) -> PermissionDecision:
        """Return whether a plan needs user confirmation."""
        if plan.danger:
            return PermissionDecision(True, "planner ne is action ko dangerous mark kiya")

        for action in plan.steps:
            decision = self.review_action(action)
            if decision.requires_confirmation:
                return decision
        return PermissionDecision(False)

    def review_action(self, action: Action) -> PermissionDecision:
        """Return whether one action needs confirmation."""
        if action.agent == "terminal":
            return self._review_terminal(action)

        dangerous_pairs = {
            ("filesystem", "delete"): "file delete karna hai",
            ("system", "shutdown"): "Mac shutdown karna hai",
            ("system", "restart"): "Mac restart karna hai",
        }
        reason = dangerous_pairs.get((action.agent, action.action))
        if reason:
            return PermissionDecision(True, reason)
        return PermissionDecision(False)

    def _review_terminal(self, action: Action) -> PermissionDecision:
        command = str(action.args.get("command") or "")
        lowered = command.lower()
        for pattern in self.config.dangerous_patterns:
            if pattern.lower() in lowered:
                return PermissionDecision(True, f"terminal command sensitive hai: {pattern}")

        try:
            program = shlex.split(command)[0]
        except (IndexError, ValueError):
            return PermissionDecision(False)

        if program not in self.config.allowed_shell_without_confirm:
            return PermissionDecision(True, f"terminal command run karni hai: {program}")
        return PermissionDecision(False)
