# Qazi Core Refactor — Phase 1

> **Goal:** 601-line qazi.py monolith ko modular structure mein todna. Features unchanged, sirf code organization.

**Architecture:** Flat packages — `core/` for brain/speech/executor, `tools/` for individual capabilities. Main `qazi.py` becomes thin entry point (~40 lines). All existing behavior preserved.

**Tech Stack:** Python 3.14, speechrecognition, requests, subprocess, osascript

---

### Task 1: Create config.py — extract constants
**Files:** Create `config.py`

Extract: `KEY_FILE`, `PROJECTS`, `SYSTEM` prompt string. No logic changes.

### Task 2: Create tools/system.py — shared utilities
**Files:** Create `tools/__init__.py`, `tools/system.py`

Extract: `osa()`, `key_held()`, execute handlers for `open_app`, `open_url`, `open_project`, `volume_up`, `volume_down`, `mute`, `search`, `applescript`, `shell`, `chat`.

### Task 3: Create tools/chrome.py — Chrome JS/tab helpers
**Files:** Create `tools/chrome.py`

Extract: `chrome_js()`, `YT_FIND_TAB`, `NETFLIX_FIND_TAB`, `YT_ID` regex.

### Task 4: Create tools/youtube.py — YouTube music
**Files:** Create `tools/youtube.py`

Extract: `yt_first_video()`, `open_youtube()`, `music_ctl()`, `play_screen()`.

### Task 5: Create tools/player.py — in-page video controls
**Files:** Create `tools/player.py`

Extract: `PLAYER_JS`, `player_ctl()`.

### Task 6: Create tools/netflix.py
**Files:** Create `tools/netflix.py`

Extract: `netflix_play()`.

### Task 7: Create tools/whatsapp.py
**Files:** Create `tools/whatsapp.py`

Extract: `whatsapp_send()`.

### Task 8: Create core/speech.py — TTS and STT
**Files:** Create `core/__init__.py`, `core/speech.py`

Extract: `speak()`, `beep()`, `greet()`, `listen()`, `listen_for_wake()`.

### Task 9: Create core/brain.py — DeepSeek LLM
**Files:** Create `core/brain.py`

Extract: `HISTORY`, `parse_reply()`, `think()`. Uses `config.SYSTEM`.

### Task 10: Create core/executor.py — central dispatcher
**Files:** Create `core/executor.py`

Extract: `execute()`, `confirm()`. Routes to tool modules.

### Task 11: Rewrite qazi.py — slim entry point
**Files:** Rewrite `qazi.py` (preserve `--check` support)

Imports from core/ and tools/, main loop with push-to-talk.

### Task 12: Verification — run self-check
**Command:** `cd /Users/dev/voice-assistant && source .venv/bin/activate && python3 qazi.py --check`

Expected: `✅ sab checks pass`

---

**Ursule — import path rewire:** Test `python3 -c "from tools.system import osa; print(osa('return \"hello\"'))"` from /Users/dev/voice-assistant.
