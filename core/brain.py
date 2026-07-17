"""DeepSeek LLM brain — intent parsing via JSON-structured prompts."""

import json

import config


# Session conversation history (last 8 messages)
HISTORY: list[dict] = []


def parse_reply(content: str) -> tuple[list[tuple[str, str]], str, bool]:
    """Parse DeepSeek JSON response into steps + say text + danger flag."""
    try:
        d = json.loads(content)
        if isinstance(d.get("steps"), list) and d["steps"]:
            steps = [
                (s.get("action") or "chat", str(s.get("arg") or ""))
                for s in d["steps"]
                if isinstance(s, dict)
            ]
        else:
            steps = [(d.get("action") or "chat", str(d.get("arg") or ""))]
        return steps or [("chat", "")], d.get("say") or "ji bolo", bool(d.get("danger"))
    except Exception:
        return [("chat", "")], content.strip() or "ji bolo", False


def think(api_key: str, command: str) -> tuple[list[tuple[str, str]], str, bool]:
    """Send command to DeepSeek, parse response."""
    import requests

    try:
        msgs = (
            [{"role": "system", "content": config.SYSTEM}]
            + HISTORY[-8:]
            + [{"role": "user", "content": command}]
        )
        r = requests.post(
            "https://api.deepseek.com/v1/chat/completions",
            headers={"Authorization": f"Bearer {api_key}"},
            json={
                "model": "deepseek-chat",
                "response_format": {"type": "json_object"},
                "messages": msgs,
                "temperature": 0.3,
                "max_tokens": 256,
            },
            timeout=12,
        )
        content = r.json()["choices"][0]["message"]["content"]
        HISTORY.append({"role": "user", "content": command})
        HISTORY.append({"role": "assistant", "content": content})
        del HISTORY[:-8]
        return parse_reply(content)
    except Exception as e:
        return [("chat", "")], f"yar net ya API ka masla hai: {type(e).__name__}", False
