import json
from pathlib import Path

HISTORY_FILE = Path(__file__).resolve().parents[2] / "history.json"
MAX_MESSAGES = 50


def _clean(messages):
    kept = [
        {"role": m["role"], "content": m["content"]}
        for m in messages
        if m.get("role") in ("user", "assistant") and m.get("content")
    ]
    while kept and kept[0]["role"] != "user":
        kept.pop(0)
    return kept


def load_history():
    if not HISTORY_FILE.exists():
        return []
    try:
        data = json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
    except Exception:
        return []
    return _clean(data)


def save_history(history):
    saved = _clean(history)[-MAX_MESSAGES:]
    saved = _clean(saved)
    HISTORY_FILE.write_text(
        json.dumps(saved, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )