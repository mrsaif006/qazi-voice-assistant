"""Base helpers for Qazi agents."""

from __future__ import annotations

from core.events import Action, ExecutionResult


class BaseAgent:
    """Common behavior for capability-specific agents."""

    name = "base"

    def unsupported(self, action: Action) -> ExecutionResult:
        """Return a consistent unsupported-action result."""
        return ExecutionResult(False, f"{self.name}.{action.action} abhi supported nahi hai.")
