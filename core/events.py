"""Shared typed events and plan models for Qazi."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class Action:
    """A single tool action requested by the planner."""

    agent: str
    action: str
    args: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class Plan:
    """Structured plan returned by the LLM planning layer."""

    steps: list[Action] = field(default_factory=list)
    say: str = "Ji sir."
    danger: bool = False


@dataclass(frozen=True)
class ExecutionResult:
    """Result produced after executing a plan."""

    ok: bool
    message: str = ""
    data: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class PermissionDecision:
    """Permission review result for a planned action or plan."""

    requires_confirmation: bool
    reason: str = ""
