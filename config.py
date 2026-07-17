"""Central configuration for Qazi AI Desktop Assistant."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

# ── Project root ──────────────────────────────────────────
PROJECT_ROOT = Path(__file__).resolve().parent
PROMPTS_DIR = PROJECT_ROOT / "prompts"
LOGS_DIR = PROJECT_ROOT / "logs"
MEMORY_DIR = PROJECT_ROOT / "memory" / "data"
PLUGINS_DIR = PROJECT_ROOT / "plugins"
KEY_FILE = Path.home() / ".qazi_key"

# Ensure directories exist
LOGS_DIR.mkdir(parents=True, exist_ok=True)
MEMORY_DIR.mkdir(parents=True, exist_ok=True)


# ── DeepSeek API ──────────────────────────────────────────
@dataclass
class DeepSeekConfig:
    api_key: str = field(
        default_factory=lambda: os.getenv("DEEPSEEK_API_KEY", "")
    )
    base_url: str = "https://api.deepseek.com/v1"
    model: str = "deepseek-chat"
    temperature: float = 0.3
    max_tokens: int = 1024
    timeout: int = 15  # seconds

    @property
    def is_configured(self) -> bool:
        return bool(self.api_key)

    def load_key_from_file(self, path: Optional[Path] = None) -> bool:
        """Load API key from ~/.qazi_key (legacy) or env var."""
        key_file = path or Path.home() / ".qazi_key"
        if key_file.exists():
            self.api_key = key_file.read_text().strip()
            return bool(self.api_key)
        return False


# ── Speech / Voice ────────────────────────────────────────
@dataclass
class SpeechConfig:
    # STT — Google Speech Recognition (tested, reliable for Urdu)
    stt_provider: str = "google"  # "google" | "whisper" (future)
    stt_languages: list[str] = field(
        default_factory=lambda: ["ur", "en-US", "hi"]
    )
    stt_timeout: int = 10  # seconds
    stt_phrase_limit: int = 12  # seconds

    # Whisper settings (future)
    whisper_model: str = "base"  # tiny | base | small | medium | large

    # TTS — macOS `say` (Lekha Hindi voice, natural desi accent)
    tts_provider: str = "macos_say"  # "macos_say" | "piper" | "elevenlabs"
    tts_voice: str = "Lekha"
    tts_fallback_voices: list[str] = field(
        default_factory=lambda: ["Veena", "Samantha"]
    )
    tts_rate: int = 180  # words per minute
    tts_timeout: int = 20  # seconds

    # Activation mode
    activation_mode: str = "push_to_talk"  # "push_to_talk" | "wake_word"
    push_to_talk_key: int = 58  # left Option (Alt) key code

    # Wake word config (future)
    wake_words: list[str] = field(
        default_factory=lambda: [
            "hey qazi", "qazi", "ok qazi", "kazi", "crazy"
        ]
    )


# ── Browser (Playwright) ──────────────────────────────────
@dataclass
class BrowserConfig:
    browser_type: str = "chromium"  # "chromium" | "chrome" | "safari"
    headless: bool = False
    viewport_width: int = 1100
    viewport_height: int = 800
    user_data_dir: Path = Path.home() / ".qazi_browser_profile"
    default_timeout: int = 15000  # ms
    slow_mo: int = 0  # ms delay between actions (0 = fast)

    # WhatsApp Web
    whatsapp_user_data: Path = Path.home() / ".qazi_whatsapp_profile"
    whatsapp_url: str = "https://web.whatsapp.com"


# ── Memory ─────────────────────────────────────────────────
@dataclass
class MemoryConfig:
    backend: str = "sqlite"  # "sqlite" | "chroma" | "qdrant" (future)
    db_path: Path = MEMORY_DIR / "qazi_memory.db"
    max_history_messages: int = 20  # conversation context window
    embedding_model: str = "text-embedding-3-small"  # for vector search


# ── Permissions / Security ────────────────────────────────
@dataclass
class PermissionsConfig:
    dangerous_patterns: list[str] = field(
        default_factory=lambda: [
            "rm -rf", "rm -r", "delete", "trash",
            "shutdown", "restart", "reboot",
            "git push --force", "git push -f",
            "sudo", "format", "dd if=",
        ]
    )
    confirm_before_execute: bool = True
    allowed_shell_without_confirm: list[str] = field(
        default_factory=lambda: [
            "ls", "pwd", "echo", "cat", "head", "tail",
            "find", "which", "date", "whoami", "uname",
        ]
    )


# ── Logging ───────────────────────────────────────────────
@dataclass
class LoggingConfig:
    level: str = "INFO"  # DEBUG | INFO | WARNING | ERROR
    file: Path = LOGS_DIR / "qazi.log"
    max_size_mb: int = 10
    backup_count: int = 3
    format: str = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"


# ── Projects (user-specific) ──────────────────────────────
PROJECTS = {
    "probe": str(Path.home() / "Desktop" / "Probe" / "probe-frontend"),
    "probe v2": str(Path.home() / "Desktop" / "Probe-v2" / "probe-frontend-v2"),
    "voice": str(PROJECT_ROOT),
    "sky bridge": str(Path.home() / "Downloads" / "sky-bridge-international"),
}


@dataclass(frozen=True)
class Settings:
    """Runtime settings passed through dependency injection."""

    deepseek: DeepSeekConfig = field(default_factory=DeepSeekConfig)
    speech: SpeechConfig = field(default_factory=SpeechConfig)
    browser: BrowserConfig = field(default_factory=BrowserConfig)
    memory: MemoryConfig = field(default_factory=MemoryConfig)
    permissions: PermissionsConfig = field(default_factory=PermissionsConfig)
    logging: LoggingConfig = field(default_factory=LoggingConfig)
    projects: dict[str, str] = field(default_factory=lambda: dict(PROJECTS))

    @classmethod
    def from_env(cls) -> "Settings":
        """Build settings from environment variables and legacy key file."""
        settings = cls()
        if not settings.deepseek.api_key:
            settings.deepseek.load_key_from_file(KEY_FILE)
        return settings


# ── Singleton config instances ────────────────────────────
deepseek = DeepSeekConfig()
speech = SpeechConfig()
browser = BrowserConfig()
memory_cfg = MemoryConfig()
permissions = PermissionsConfig()
logging_cfg = LoggingConfig()

SYSTEM = (
    "You are Qazi, a Roman Urdu macOS desktop assistant. "
    "You plan only; Python executes. Return JSON with steps, where each step "
    "has agent, action, and arguments. Keep responses concise and natural."
)
