"""Netflix search and play automation."""

import time
import urllib.parse
import webbrowser

from tools.chrome import chrome_js, NETFLIX_FIND_TAB
from tools.system import osa


def netflix_play(arg: str) -> str | None:
    """arg = '<title>' or '<title> | season N' or '<title> | episode N'."""
    parts = [p.strip() for p in arg.split("|")]
    title = parts[0] if parts else arg
    season = parts[1].replace("season ", "").strip() if len(parts) > 1 else None
    episode = parts[2].strip() if len(parts) > 2 else None

    search_url = f"https://www.netflix.com/search?q={urllib.parse.quote(title)}"
    do = f'set URL of t to "{search_url}"\\nset active tab index of w to idx\\nset index of w to 1\\nactivate'
    els = f'open location "{search_url}"\\nactivate'
    try:
        r = osa(NETFLIX_FIND_TAB.replace("{DO}", do).replace("{ELSE}", els), timeout=10)
        if r.returncode != 0:
            webbrowser.open(search_url)
    except Exception:
        webbrowser.open(search_url)

    time.sleep(3)  # Netflix page load

    # Click first result — try multiple selectors
    click_js = '''var el=document.querySelector('a[href*="/watch/"]')||document.querySelector('.title-card')||document.querySelector('[data-uia="title-card"]');if(el){el.click()}else{var links=document.querySelectorAll('a');for(var i=0;i<links.length;i++){if(links[i].href.indexOf("/watch/")>-1){links[i].click();break}}}'''
    err, _ = chrome_js(NETFLIX_FIND_TAB, click_js)
    if err:
        return f"Netflix pe {title} search kar diya — play button khud daba do yar (JS setting off hai shayad)"

    time.sleep(3)

    # Title page — click Play
    play_js = '''var btns=document.querySelectorAll('a,button');for(var i=0;i<btns.length;i++){var t=(btns[i].textContent||btns[i].getAttribute('aria-label')||'').toLowerCase();if(t.indexOf('play')>-1||t.indexOf('resume')>-1){btns[i].click();break}}'''
    chrome_js(NETFLIX_FIND_TAB, play_js)

    # Season/episode — best effort
    if season:
        time.sleep(2)
        season_js = f'''var tabs=document.querySelectorAll('button,[role="tab"]');for(var i=0;i<tabs.length;i++){{if(tabs[i].textContent.trim()==="{season}"){{tabs[i].click();break}}}}'''
        chrome_js(NETFLIX_FIND_TAB, season_js)
    if episode:
        time.sleep(1)
        ep_js = f'''var rows=document.querySelectorAll('a,[role="link"]');for(var i=0;i<rows.length;i++){{var t=rows[i].textContent.trim();if(t.indexOf("Episode {episode}")>-1||t.indexOf("Episode{episode}")>-1){{rows[i].click();break}}}}'''
        chrome_js(NETFLIX_FIND_TAB, ep_js)

    return None
