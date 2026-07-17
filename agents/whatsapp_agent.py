"""WhatsApp agent using browser automation behind a stable interface."""

from __future__ import annotations

from agents.base import BaseAgent
from core.events import Action, ExecutionResult
from tools.whatsapp import whatsapp_send


class WhatsAppAgent(BaseAgent):
    """Sends or opens WhatsApp chats."""

    name = "whatsapp"

    def handle(self, action: Action) -> ExecutionResult:
        if action.action == "send":
            payload = str(action.args.get("payload") or "")
            if not payload:
                name = str(
                    action.args.get("name")
                    or action.args.get("recipient")
                    or action.args.get("contact")
                    or action.args.get("to")
                    or ""
                )
                message = str(
                    action.args.get("message")
                    or action.args.get("text")
                    or action.args.get("body")
                    or ""
                )
                payload = f"{name} | {message}" if message else name
            error = whatsapp_send(payload)
            return ExecutionResult(error is None, error or "")
        return self.unsupported(action)
