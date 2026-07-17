"""Application entrypoint for Qazi AI Desktop Assistant."""

from __future__ import annotations

import argparse
import sys
import time

import config
from core.brain import DeepSeekBrain
from core.executor import AgentExecutor, build_default_executor
from core.logger import get_logger
from core.memory import MemoryService
from core.permissions import PermissionService
from core.speech import SpeechService

LOG = get_logger(__name__)


class QaziApp:
    """Coordinates voice input, planning, permission checks, and execution."""

    def __init__(
        self,
        brain: DeepSeekBrain,
        executor: AgentExecutor,
        speech: SpeechService,
        memory: MemoryService,
        permissions: PermissionService,
    ) -> None:
        self.brain = brain
        self.executor = executor
        self.speech = speech
        self.memory = memory
        self.permissions = permissions

    def run_once(self, command: str) -> str:
        """Plan and execute one user command."""
        plan = self.brain.plan(command)
        self.memory.remember_interaction(command, plan.say)

        decision = self.permissions.review_plan(plan)
        if decision.requires_confirmation and not self.speech.confirm(decision.reason):
            return "Theek hai, cancel kar diya."

        result = self.executor.execute(plan)
        return result.message or plan.say

    def run_voice_loop(self) -> None:
        """Run the push-to-talk assistant loop."""
        LOG.info("qazi started")
        self.speech.beep()
        self.speech.speak(f"{self.speech.greet()}. Option key daba kar bolo.")

        while True:
            try:
                if not self.speech.push_to_talk_pressed():
                    time.sleep(0.15)
                    continue

                self.speech.beep()
                command = self.speech.listen()
                if not command:
                    continue

                LOG.info("heard command: %s", command)
                if self._is_exit(command):
                    self.speech.speak("Theek hai ji, Allah Hafiz.")
                    break

                response = self.run_once(command)
                LOG.info("response: %s", response)
                self.speech.speak(response)
            except KeyboardInterrupt:
                self.speech.speak("Allah Hafiz.")
                break
            except Exception:
                LOG.exception("voice loop failed")
                self.speech.speak("Maaf kijiye, ek masla aa gaya. Main dobara try karta hoon.")
                time.sleep(1)

    @staticmethod
    def _is_exit(command: str) -> bool:
        lowered = command.lower()
        return any(token in lowered for token in ("bye", "exit", "qazi band", "band ho ja", "chup ho ja"))


def build_app() -> QaziApp:
    """Build the application graph with explicit dependencies."""
    settings = config.Settings.from_env()
    memory = MemoryService(settings.memory)
    speech = SpeechService(settings.speech)
    permissions = PermissionService(settings.permissions)
    brain = DeepSeekBrain(settings.deepseek, memory)
    executor = build_default_executor(settings)
    return QaziApp(brain, executor, speech, memory, permissions)


def self_check() -> None:
    """Run lightweight checks that do not require microphone, browser, or network."""
    from core.events import Action, Plan
    from core.planner import parse_plan

    plan = parse_plan('{"steps":[{"agent":"browser","action":"search","query":"FastAPI"}],"say":"ho gaya"}')
    assert plan.steps == [Action(agent="browser", action="search", args={"query": "FastAPI"})]
    assert parse_plan("total garbage").say == "total garbage"
    assistant_plan = Plan(steps=[Action(agent="assistant", action="chat", args={"text": "Ji sir."})], say="fallback")
    assert build_app().executor.execute(assistant_plan).message == "Ji sir."
    assert build_app().permissions.review_plan(
        Plan(steps=[Action(agent="terminal", action="run", args={"command": "rm -rf /tmp/x"})])
    ).requires_confirmation
    print("sab checks pass")


def main(argv: list[str] | None = None) -> int:
    """Parse CLI arguments and run Qazi."""
    parser = argparse.ArgumentParser(description="Qazi AI Desktop Assistant")
    parser.add_argument("--check", action="store_true", help="run local self-checks")
    parser.add_argument("--text", help="run one text command instead of voice mode")
    args = parser.parse_args(argv)

    if args.check:
        self_check()
        return 0

    app = build_app()
    if args.text:
        print(app.run_once(args.text))
        return 0

    app.run_voice_loop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
