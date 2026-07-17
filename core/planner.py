"""Plan parsing and compatibility helpers for LLM output."""

from __future__ import annotations

import json
from typing import Any

from core.events import Action, Plan


LEGACY_ACTIONS: dict[str, tuple[str, str, str]] = {
    "open_app": ("system", "open_app", "name"),
    "open_url": ("browser", "open_url", "url"),
    "open_project": ("filesystem", "open_project", "name"),
    "play_music": ("youtube", "play_music", "query"),
    "music_ctl": ("youtube", "control", "command"),
    "player_ctl": ("browser", "player_control", "command"),
    "netflix": ("netflix", "play", "query"),
    "play_screen": ("youtube", "play_screen", "index"),
    "whatsapp": ("whatsapp", "send", "payload"),
    "search": ("browser", "search", "query"),
    "volume_up": ("system", "volume_up", "amount"),
    "volume_down": ("system", "volume_down", "amount"),
    "mute": ("system", "mute", "enabled"),
    "applescript": ("system", "applescript", "script"),
    "shell": ("terminal", "run", "command"),
    "chat": ("assistant", "chat", "text"),
}


def parse_plan(content: str) -> Plan:
    """Parse DeepSeek JSON into a typed plan."""
    text = content.strip()
    if not text:
        return Plan(say="Ji bolo.")

    try:
        payload = json.loads(text)
    except json.JSONDecodeError:
        return Plan(steps=[Action(agent="assistant", action="chat", args={"text": ""})], say=text)

    if not isinstance(payload, dict):
        return Plan(say="Ji bolo.")

    raw_steps = payload.get("steps")
    if not isinstance(raw_steps, list) or not raw_steps:
        raw_steps = [payload]

    steps = [_parse_action(step) for step in raw_steps if isinstance(step, dict)]
    return Plan(
        steps=steps or [Action(agent="assistant", action="chat", args={"text": ""})],
        say=str(payload.get("say") or "Ji sir."),
        danger=bool(payload.get("danger")),
    )


def _parse_action(step: dict[str, Any]) -> Action:
    """Normalize modern and legacy action shapes into Action."""
    if "agent" in step:
        args = dict(step.get("args") or {})
        for key, value in step.items():
            if key not in {"agent", "action", "args"}:
                args.setdefault(key, value)
        return Action(agent=str(step.get("agent") or "assistant"), action=str(step.get("action") or "chat"), args=args)

    legacy_action = str(step.get("action") or "chat")
    agent, action, arg_name = LEGACY_ACTIONS.get(legacy_action, ("assistant", legacy_action, "value"))
    arg_value = step.get("arg", "")
    return Action(agent=agent, action=action, args={arg_name: arg_value})


def plan_to_legacy(plan: Plan) -> tuple[list[tuple[str, str]], str, bool]:
    """Convert a Plan to the tuple shape used by the older self-checks."""
    reverse = {(agent, action): legacy for legacy, (agent, action, _arg) in LEGACY_ACTIONS.items()}
    steps: list[tuple[str, str]] = []
    for step in plan.steps:
        legacy_action = reverse.get((step.agent, step.action), step.action)
        value = next(iter(step.args.values()), "")
        steps.append((legacy_action, str(value)))
    return steps, plan.say, plan.danger
