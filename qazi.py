"""
🔊 QAZI — Roman Urdu Voice Assistant
- Push-to-talk (Option key held)
- DeepSeek JSON mode + AppleScript/shell full access
- In-page media player control (YouTube, Netflix, any site)
- Netflix play-by-voice
- WhatsApp, Contacts, YouTube music, sab kuch

Run:   python3 qazi.py
Check: python3 qazi.py --check
"""

import os
import sys
import time

import config
from core.speech import speak, beep, greet, listen
from core.brain import think
from core.executor import execute, confirm


def load_key() -> str:
    """Load DeepSeek API key from file or prompt."""
    if os.path.exists(config.KEY_FILE):
        k = open(config.KEY_FILE).read().strip()
        if k:
            return k
    print("Paste DeepSeek API key (sk-...):")
    k = input("> ").strip()
    if not k:
        sys.exit(1)
    with open(config.KEY_FILE, "w") as f:
        f.write(k)
    os.chmod(config.KEY_FILE, 0o600)
    return k


# ═══════════════════════════════════════════════════════════
# SELF-CHECK
# ═══════════════════════════════════════════════════════════

def check():
    """Run self-tests for core logic."""
    from core.brain import parse_reply
    from tools.youtube import music_ctl
    from tools.player import player_ctl, PLAYER_JS
    from tools.chrome import YT_ID
    from tools.whatsapp import whatsapp_send

    assert parse_reply('{"steps":[{"action":"open_app","arg":"Safari"}],"say":"khol diya"}') == ([("open_app", "Safari")], "khol diya", False)
    assert parse_reply('{"steps":[{"action":"music_ctl","arg":"pause"},{"action":"shell","arg":"ls"}],"say":"ok"}') == ([("music_ctl", "pause"), ("shell", "ls")], "ok", False)
    assert parse_reply('{"action":"open_app","arg":"Safari","say":"khol diya"}') == ([("open_app", "Safari")], "khol diya", False)
    assert parse_reply('{"steps":[{"action":"shell","arg":"rm x"}],"say":"pakka?","danger":true}') == ([("shell", "rm x")], "pakka?", True)
    assert parse_reply("total garbage") == ([("chat", "")], "total garbage", False)
    assert parse_reply("") == ([("chat", "")], "ji bolo", False)
    assert execute("open_project", "nahi-hai") == "nahi-hai project nahi mila"
    assert execute("chat", "") is None
    assert YT_ID.search('xx"videoId":"B7SkAq_94J8"yy').group(1) == "B7SkAq_94J8"
    assert whatsapp_send("") == "kiska naam bolna tha yar?"
    assert "samajh nahi" in (music_ctl("volume") or "")
    assert execute("player_ctl", "xyz") == "'xyz' nahi pata — vol_up, vol_down, play_pause, mute ya fullscreen bolo"
    assert all(k in PLAYER_JS for k in ["vol_up", "vol_down", "play_pause", "mute", "fullscreen"])
    print("✅ sab checks pass")


# ═══════════════════════════════════════════════════════════
# MAIN — PUSH-TO-TALK LOOP
# ═══════════════════════════════════════════════════════════

def main():
    from tools.system import key_held

    api_key = load_key()
    print("🔊 QAZI ready — Option key dabao, bolo (song baj raha ho to bhi sirf tumhari awaz sunega)")
    beep()
    peek = greet()
    speak(f"{peek}. Option key daba kar bolo, chhorne tak sunta rahunga")

    while True:
        try:
            # Push-to-talk: sirf Option hold hone pe listen
            if not key_held():
                time.sleep(0.15)
                continue

            beep()
            cmd = listen(timeout=10, phrase_limit=12)
            if not cmd:
                continue
            print(f"  🎤 {cmd}")

            if any(w in cmd.lower() for w in ["bye", "exit", "qazi band", "band ho ja", "chup ho ja"]):
                speak("theek hai ji, Allah Hafiz!")
                print("👋")
                break

            steps, say, danger = think(api_key, cmd)
            for a, g in steps:
                print(f"  🧠 {a} | {g}" + (" ⚠️ DANGER" if danger else ""))

            if danger and not confirm():
                speak("theek hai, cancel kar diya")
                print("  🚫 cancelled")
                continue

            err = None
            for a, g in steps:
                err = execute(a, g)
                if err:
                    break
            resp = err or say
            print(f"  ✅ {resp}")
            speak(resp)

        except KeyboardInterrupt:
            speak("Allah Hafiz!")
            print("\n👋")
            break
        except Exception as e:
            print(f"  ❌ {e}")
            time.sleep(1)


if __name__ == "__main__":
    check() if "--check" in sys.argv else main()
