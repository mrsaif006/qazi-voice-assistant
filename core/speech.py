"""Speech I/O — TTS, STT, wake-word detection."""

import subprocess
from datetime import datetime


def speak(text: str):
    """macOS TTS — Hindi voice (Lekha) with fallback."""
    for v in ["Lekha", "Samantha"]:
        try:
            subprocess.run(["say", "-v", v, "-r", "180", text], timeout=20)
            return
        except Exception:
            continue


def beep():
    """Play system beep sound."""
    try:
        subprocess.run(["afplay", "/System/Library/Sounds/Purr.aiff"], timeout=2)
    except Exception:
        pass


def greet() -> str:
    """Return time-appropriate greeting."""
    h = datetime.now().hour
    if 5 <= h < 12:
        return "Good morning! bolo kya karna hai"
    if 12 <= h < 17:
        return "Good afternoon! ji bolo"
    if 17 <= h < 21:
        return "Good evening! bolo"
    return "Good night! itni raat ko bhi hazir hoon, bolo"


def listen(timeout=8, phrase_limit=12) -> str | None:
    """Record and transcribe via Google STT — Urdu first, then English, then Hindi."""
    try:
        import speech_recognition as sr
        r = sr.Recognizer()
        with sr.Microphone() as source:
            r.adjust_for_ambient_noise(source, duration=0.4)
            r.pause_threshold = 1.0
            audio = r.listen(source, timeout=timeout, phrase_time_limit=phrase_limit)
        for lang in ["ur", "en-US", "hi"]:
            try:
                t = r.recognize_google(audio, language=lang)
                if t and t.strip():
                    return t.strip()
            except Exception:
                continue
        return None
    except Exception:
        return None


def listen_for_wake() -> bool:
    """Cheap idle listen — sirf wake word check, no DeepSeek call."""
    try:
        import speech_recognition as sr
        r = sr.Recognizer()
        with sr.Microphone() as source:
            r.adjust_for_ambient_noise(source, duration=0.2)
            r.energy_threshold = r.energy_threshold * 1.2
            try:
                audio = r.listen(source, timeout=2, phrase_time_limit=1.5)
            except sr.WaitTimeoutError:
                return False
        for lang in ["ur", "en-US", "hi"]:
            try:
                t = r.recognize_google(audio, language=lang).lower().strip()
                if any(w in t for w in ["hey qazi", "qazi", "ok qazi", "kazi", "crazy", "casey"]):
                    return True
            except Exception:
                continue
        return False
    except Exception:
        return False
