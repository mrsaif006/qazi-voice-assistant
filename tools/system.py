"""System utilities — osascript, app control, volume, shell execution."""

import subprocess
import webbrowser
from pathlib import Path
import config


def osa(script: str, timeout=30) -> subprocess.CompletedProcess:
    """Run AppleScript via osascript."""
    return subprocess.run(
        ["osascript", "-e", script],
        capture_output=True, text=True, timeout=timeout,
    )


def key_held() -> bool:
    """Check if Option (Alt) key is being held down — push-to-talk trigger."""
    try:
        import Quartz
        return bool(Quartz.CGEventSourceKeyState(0, 58))  # 58 = left Option
    except ImportError:
        return True  # fallback: always listen if pyobjc not installed


# ── action handlers (dispatched from executor) ──

def handle_open_app(arg: str) -> str | None:
    r = subprocess.run(["open", "-a", arg], capture_output=True, timeout=10)
    return None if r.returncode == 0 else f"{arg} naam ki app nahi mili yar"


def handle_open_url(arg: str) -> str | None:
    url = arg if arg.startswith("http") else f"https://{arg}"
    if "youtube.com" in url:
        from tools.youtube import open_youtube
        open_youtube(url)
    else:
        webbrowser.open(url)
    return None


def handle_open_project(arg: str) -> str | None:
    p = config.PROJECTS.get(arg.lower())
    if not p:
        return f"{arg} project nahi mila"
    subprocess.run(["open", p], timeout=10)
    return None


def handle_volume_up(_arg: str) -> str | None:
    osa("set volume output volume (output volume of (get volume settings) + 25)")
    return None


def handle_volume_down(_arg: str) -> str | None:
    osa("set volume output volume (output volume of (get volume settings) - 25)")
    return None


def handle_mute(_arg: str) -> str | None:
    osa("set volume with output muted")
    return None


def handle_search(arg: str) -> str | None:
    webbrowser.open(f"https://www.google.com/search?q={arg.replace(' ', '+')}")
    return None


def handle_applescript(arg: str) -> str | None:
    try:
        r = osa(arg)
        if r.returncode != 0:
            return f"script chali nahi: {r.stderr.strip()[:120]}"
        return None
    except subprocess.TimeoutExpired:
        return "script atak gayi, 30 second se zyada lag gaye"


def handle_shell(arg: str) -> str | None:
    try:
        r = subprocess.run(arg, shell=True, capture_output=True, text=True, timeout=30)
        out = (r.stdout or r.stderr).strip()
        return out[:150] if out else None
    except subprocess.TimeoutExpired:
        return "command atak gayi"


def handle_chat(_arg: str) -> None:
    return None


def open_path(path: Path) -> None:
    """Open a file or folder in Finder/default app."""
    subprocess.run(["open", str(path)], timeout=10)


def handle_screenshot(path: str) -> str | None:
    """Capture a screenshot through screencapture."""
    from tools.screen import ScreenTool

    try:
        ScreenTool().capture(path)
        return None
    except Exception as exc:
        return f"screenshot nahi ho saka: {type(exc).__name__}"
