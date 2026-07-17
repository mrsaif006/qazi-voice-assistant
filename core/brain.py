"""DeepSeek LLM brain - planning only, no direct computer control."""

from __future__ import annotations

import json

import requests

import config
from config import DeepSeekConfig
from core.events import Plan
from core.logger import get_logger
from core.memory import MemoryService
from core.planner import parse_plan, plan_to_legacy

LOG = get_logger(__name__)


# Session conversation history (last 8 messages)
HISTORY: list[dict] = []


def parse_reply(content: str) -> tuple[list[tuple[str, str]], str, bool]:
    """Parse DeepSeek JSON response into steps + say text + danger flag."""
    return plan_to_legacy(parse_plan(content))


class DeepSeekBrain:
    """Turns natural language into a structured execution plan."""

    def __init__(self, settings: DeepSeekConfig, memory: MemoryService) -> None:
        self.settings = settings
        self.memory = memory
        self.history: list[dict[str, str]] = []

    def plan(self, command: str) -> Plan:
        """Call DeepSeek and parse a structured plan."""
        if not self.settings.api_key:
            return Plan(say="DeepSeek API key nahi mili. DEEPSEEK_API_KEY set kar dein.")

        try:
            response = requests.post(
                f"{self.settings.base_url}/chat/completions",
                headers={"Authorization": f"Bearer {self.settings.api_key}"},
                json={
                    "model": self.settings.model,
                    "response_format": {"type": "json_object"},
                    "messages": self._messages(command),
                    "temperature": self.settings.temperature,
                    "max_tokens": self.settings.max_tokens,
                },
                timeout=self.settings.timeout,
            )
            response.raise_for_status()
            content = response.json()["choices"][0]["message"]["content"]
            self._remember_turn(command, content)
            return parse_plan(content)
        except Exception as exc:
            LOG.exception("deepseek planning failed")
            return Plan(say=f"Yar API ka masla hai: {type(exc).__name__}")

    def _messages(self, command: str) -> list[dict[str, str]]:
        context = "\n".join(self.memory.recent_context(limit=6))
        system = _load_system_prompt()
        if context:
            system = f"{system}\n\nRecent context:\n{context}"
        return [{"role": "system", "content": system}, *self.history[-8:], {"role": "user", "content": command}]

    def _remember_turn(self, command: str, content: str) -> None:
        self.history.append({"role": "user", "content": command})
        self.history.append({"role": "assistant", "content": content})
        del self.history[:-8]


def think(api_key: str, command: str) -> tuple[list[tuple[str, str]], str, bool]:
    """Send command to DeepSeek, parse response."""
    try:
        msgs = (
            [{"role": "system", "content": config.SYSTEM}]
            + HISTORY[-8:]
            + [{"role": "user", "content": command}]
        )
        r = requests.post(
            "https://api.deepseek.com/v1/chat/completions",
            headers={"Authorization": f"Bearer {api_key}"},
            json={
                "model": "deepseek-chat",
                "response_format": {"type": "json_object"},
                "messages": msgs,
                "temperature": 0.3,
                "max_tokens": 256,
            },
            timeout=12,
        )
        content = r.json()["choices"][0]["message"]["content"]
        HISTORY.append({"role": "user", "content": command})
        HISTORY.append({"role": "assistant", "content": content})
        del HISTORY[:-8]
        return parse_reply(content)
    except Exception as e:
        return [("chat", "")], f"yar net ya API ka masla hai: {type(e).__name__}", False


def _load_system_prompt() -> str:
    """Load the planner prompt from disk with a safe fallback."""
    prompt_path = config.PROMPTS_DIR / "system_prompt.md"
    try:
        return prompt_path.read_text(encoding="utf-8")
    except OSError:
        return config.SYSTEM
