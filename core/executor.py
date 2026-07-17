"""Central executor — dispatches actions to tool modules."""

from tools import system as sys_tools
from tools.youtube import yt_first_video, open_youtube, music_ctl, play_screen
from tools.player import player_ctl
from tools.netflix import netflix_play
from tools.whatsapp import whatsapp_send
from core.speech import speak, listen


def confirm() -> bool:
    """Ask user for confirmation before dangerous actions."""
    speak("pakka karna hai? haan ya nahi bolo")
    ans = listen(timeout=6, phrase_limit=4) or ""
    return any(w in ans.lower() for w in ["haan", "yes", "pakka", "kar do", "theek"])


def execute(action: str, arg: str) -> str | None:
    """Route action → arg to the correct tool handler. Returns error string or None on success."""
    if action == "open_app":
        return sys_tools.handle_open_app(arg)
    if action == "open_url":
        return sys_tools.handle_open_url(arg)
    if action == "open_project":
        return sys_tools.handle_open_project(arg)
    if action == "play_music":
        open_youtube(yt_first_video(arg))
        return None
    if action == "music_ctl":
        return music_ctl(arg.lower().strip())
    if action == "player_ctl":
        return player_ctl(arg.lower().strip())
    if action == "netflix":
        return netflix_play(arg)
    if action == "play_screen":
        return play_screen(arg)
    if action == "whatsapp":
        return whatsapp_send(arg)
    if action == "search":
        return sys_tools.handle_search(arg)
    if action == "volume_up":
        return sys_tools.handle_volume_up(arg)
    if action == "volume_down":
        return sys_tools.handle_volume_down(arg)
    if action == "mute":
        return sys_tools.handle_mute(arg)
    if action == "applescript":
        return sys_tools.handle_applescript(arg)
    if action == "shell":
        return sys_tools.handle_shell(arg)
    if action == "chat":
        return sys_tools.handle_chat(arg)
    return None
