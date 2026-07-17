"""YouTube search, play, music control, and play-screen utilities."""

import re
import time
import urllib.parse
import webbrowser

import requests

from tools.chrome import chrome_js, YT_FIND_TAB, YT_ID
from tools.system import osa


def yt_first_video(query: str) -> str:
    """Search YouTube, return first video watch URL (or search page on failure)."""
    search_url = f"https://www.youtube.com/results?search_query={query.replace(' ', '+')}"
    try:
        html = requests.get(
            "https://www.youtube.com/results",
            params={"search_query": query},
            headers={"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)"},
            timeout=8,
        ).text
        m = YT_ID.search(html)
        return f"https://www.youtube.com/watch?v={m.group(1)}" if m else search_url
    except Exception:
        return search_url


def open_youtube(url: str):
    """Open/reuse YouTube tab with given URL."""
    do = f'set URL of t to "{url}"\\nset active tab index of w to idx\\nset index of w to 1\\nactivate'
    els = f'open location "{url}"\\nactivate'
    try:
        r = osa(
            YT_FIND_TAB.replace("{DO}", do).replace("{ELSE}", els),
            timeout=10,
        )
        if r.returncode != 0:
            webbrowser.open(url)
    except Exception:
        webbrowser.open(url)


def music_ctl(cmd: str) -> str | None:
    """Pause/play/next on YouTube tab — JS first, keyboard fallback."""
    js = {
        "pause": "document.querySelector('video').pause()",
        "play": "document.querySelector('video').play()",
        "next": "document.querySelector('.ytp-next-button').click()",
    }.get(cmd)
    if not js:
        return f"'{cmd}' samajh nahi aya — pause, play ya next bolo"

    err, _ = chrome_js(YT_FIND_TAB, js)
    if not err:
        return None
    if "no_tab" in (err or ""):
        return "koi YouTube tab khula nahi hai yar"

    # JS off — keyboard fallback
    key = {"pause": "k", "play": "k", "next": "N"}[cmd]
    focus = "set active tab index of w to idx\\nset index of w to 1\\nactivate"
    osa(
        YT_FIND_TAB.replace("{DO}", focus).replace("{ELSE}", 'return "no_tab"'),
        timeout=10,
    )
    time.sleep(0.5)
    r2 = osa(f'tell application "System Events" to keystroke "{key}"', timeout=5)
    if r2.returncode != 0:
        return "Chrome: View > Developer > Allow JavaScript from Apple Events ON karo, phir seedha chalega"
    return None


def play_screen(arg: str) -> str | None:
    """Play nth video from current YouTube search results page."""
    try:
        nth = max(1, int(arg or "1"))
    except ValueError:
        nth = 1

    r = osa(
        YT_FIND_TAB.replace("{DO}", "return URL of t").replace("{ELSE}", 'return "no_tab"'),
        timeout=10,
    )
    url = (r.stdout or "").strip()
    if r.returncode != 0 or url == "no_tab" or not url:
        return "koi YouTube tab khula nahi hai yar"
    if "search_query=" not in url:
        return "screen pe search results nahi hain — song ka naam bolo"

    query = urllib.parse.unquote_plus(url.split("search_query=")[1].split("&")[0])
    try:
        html = requests.get(
            "https://www.youtube.com/results",
            params={"search_query": query},
            headers={"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)"},
            timeout=8,
        ).text
        ids = list(dict.fromkeys(YT_ID.findall(html)))
        if len(ids) < nth:
            return f"itne results nahi mile, sirf {len(ids)} hain"
        open_youtube(f"https://www.youtube.com/watch?v={ids[nth - 1]}")
        return None
    except Exception:
        return "results parhne mein masla aa gaya, song ka naam bol do"
