# Qazi AI Desktop Assistant

Qazi is a Roman Urdu macOS desktop assistant built as a production Python app. The LLM plans, Python executes, and every capability lives behind an agent/tool boundary.

## Run
```bash
cd /Users/dev/voice-assistant
source .venv/bin/activate
python3 app.py
```

Legacy wrapper:

```bash
python3 qazi.py
```

## Architecture

- `app.py`: application composition and push-to-talk loop
- `core/brain.py`: DeepSeek planning only
- `core/planner.py`: JSON plan parsing and legacy compatibility
- `core/executor.py`: typed action dispatch to agents
- `core/permissions.py`: confirmation gates for sensitive operations
- `agents/`: capability modules for browser, WhatsApp, terminal, system, filesystem, media, and future integrations
- `tools/`: low-level OS, browser, shell, clipboard, keyboard, mouse, and screen primitives
- `memory/`: SQLite-backed long-term memory with a vector placeholder
- `prompts/system_prompt.md`: planner contract and Roman Urdu behavior

## Voice

Push-to-talk is the current activation path. Faster Whisper and Piper are listed as the target STT/TTS stack, while the current implementation keeps the existing macOS/Google fallbacks usable during migration.

## Safety

Qazi requires confirmation before dangerous terminal commands, deletion, shutdown, restart, and force pushes. The LLM never executes directly; it only returns structured plans.

## Examples

| Tum bolo | Qazi plan kare |
|---|---|
| "Chrome kholo aur FastAPI search karo" | `browser.search` |
| "Ali ko WhatsApp karo ke der ho jayegi" | `whatsapp.send` |
| "Probe v2 VS Code mein kholo" | `vscode.open_project` |
| "screenshot le lo" | `vision.screenshot` |
| "terminal mein pwd chalao" | `terminal.run` |

## Test
```bash
python3 app.py --check
```
