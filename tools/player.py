"""In-page video player control — any website with a <video> element."""

import time

from tools.chrome import chrome_js, YT_FIND_TAB, NETFLIX_FIND_TAB
from tools.system import osa

PLAYER_JS = {
    "vol_up":     'var v=document.querySelector("video");if(v){v.muted=false;v.volume=Math.min(1,v.volume+0.15)}',
    "vol_down":   'var v=document.querySelector("video");if(v){v.volume=Math.max(0,v.volume-0.15)}',
    "play_pause": 'var v=document.querySelector("video");if(v){v.paused?v.play():v.pause()}',
    "mute":       'var v=document.querySelector("video");if(v){v.muted=!v.muted}',
    "fullscreen": 'var v=document.querySelector("video");if(v){v.requestFullscreen?v.requestFullscreen():v.webkitEnterFullscreen()}',
    # YouTube-specific (more reliable — hits YouTube's own player API)
    "yt_vol_up":   'var p=document.querySelector(".html5-video-player");var v=document.querySelector("video");var cur=p?p.getVolume():v?Math.round(v.volume*100):50;var nv=Math.min(100,cur+5);if(p){p.setVolume(nv);p.unMute()}else if(v){v.volume=nv/100;v.muted=false}',
    "yt_vol_down": 'var p=document.querySelector(".html5-video-player");var v=document.querySelector("video");var cur=p?p.getVolume():v?Math.round(v.volume*100):50;var nv=Math.max(0,cur-5);if(p){p.setVolume(nv)}else if(v){v.volume=nv/100}',
}


def player_ctl(cmd: str) -> str | None:
    """Any website — find first active <video> player, control via JS (primary) or keyboard/system (fallback)."""
    cmd = cmd.lower().strip()
    if cmd not in PLAYER_JS:
        return f"'{cmd}' nahi pata — vol_up, vol_down, play_pause, mute ya fullscreen bolo"

    js = PLAYER_JS[cmd]

    # Layer 1: YouTube-specific JS (most reliable, needs JS-from-AppleEvents ON)
    if cmd in ("vol_up", "vol_down"):
        yt_js = PLAYER_JS.get(f"yt_{cmd}", js)
        err, _ = chrome_js(YT_FIND_TAB, yt_js)
        if not err:
            return None

    # Layer 2: Generic JS on YouTube tab
    err, _ = chrome_js(YT_FIND_TAB, js)
    if not err:
        return None

    # Layer 3: Netflix/generic tab JS
    err, _ = chrome_js(NETFLIX_FIND_TAB, js)
    if not err:
        return None

    # ══ JS failed (JS-from-AppleEvents OFF hai ya koi tab nahi) ══

    # Layer 4: YouTube KEYBOARD shortcuts (focus tab → arrow keys = player volume)
    if cmd in ("vol_up", "vol_down"):
        r = osa(
            YT_FIND_TAB.replace(
                "{DO}",
                "set active tab index of w to idx\\nset index of w to 1\\nactivate\\ndelay 0.3",
            ).replace("{ELSE}", 'return "no_tab"'),
            timeout=10,
        )
        if "no_tab" not in (r.stdout or ""):
            for _ in range(2):  # 2 presses = ~10% volume change
                osa(
                    f'tell application "System Events" to key code {126 if cmd == "vol_up" else 125}',
                    timeout=3,
                )
                time.sleep(0.08)
            return None

    # Layer 5: Focus Chrome + play/pause key
    if cmd in ("play_pause", "mute"):
        osa(
            YT_FIND_TAB.replace(
                "{DO}",
                "set active tab index of w to idx\\nset index of w to 1\\nactivate",
            ).replace("{ELSE}", 'return "no_tab"'),
            timeout=10,
        )
        time.sleep(0.3)
        if cmd == "play_pause":
            osa('tell application "System Events" to keystroke " "', timeout=3)
        else:
            osa('tell application "System Events" to keystroke "m"', timeout=3)
        return None

    # Layer 6: Last resort — system volume (always works)
    vol_script = {
        "vol_up": "set volume output volume (output volume of (get volume settings) + 10)",
        "vol_down": "set volume output volume (output volume of (get volume settings) - 10)",
        "mute": "set volume with output muted",
    }.get(cmd)
    if vol_script:
        osa(vol_script, timeout=5)
        return f"player control nahi hua (Chrome JS off hai), system awaz {'barha di' if cmd == 'vol_up' else 'kam kar di'}"
    return None
