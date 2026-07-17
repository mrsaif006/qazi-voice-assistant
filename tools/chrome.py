"""Chrome tab finder and JS injection utilities."""

import re
import subprocess
import time
from tools.system import osa

YT_ID = re.compile(r'"videoId":"([\w-]{11})"')

YT_FIND_TAB = '''
    tell application "Google Chrome"
      repeat with w in windows
        set idx to 1
        repeat with t in tabs of w
          if URL of t contains "youtube.com" then
            {DO}
            return "ok"
          end if
          set idx to idx + 1
        end repeat
      end repeat
      {ELSE}
    end tell'''

NETFLIX_FIND_TAB = YT_FIND_TAB.replace("youtube.com", "netflix.com")


def chrome_js(tab_script_template: str, js: str) -> tuple[str | None, str | None]:
    """Run JS on matched Chrome tab. Returns (error_msg | None, stdout | None)."""
    do = f'execute t javascript "{js}"\\nset active tab index of w to idx\\nset index of w to 1\\nactivate'
    els = 'return "no_tab"'
    r = osa(
        tab_script_template.replace("{DO}", do).replace("{ELSE}", els),
        timeout=10,
    )
    if r.returncode == 0 and "no_tab" not in r.stdout:
        return None, r.stdout
    return r.stdout.strip() if r.stdout else "Chrome JS execute fail", None
