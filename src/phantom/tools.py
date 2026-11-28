from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

NOTES_FILE = Path(__file__).resolve().parents[2] / "notes.txt"


def get_current_time(timezone="Asia/Kolkata"):
    try:
        now = datetime.now(ZoneInfo(timezone))
    except Exception:
        return f"Unknown timezone: {timezone}"
    return now.strftime("%A, %d %B %Y, %I:%M %p") + f" ({timezone})"


def save_note(text):
    stamp = datetime.now(ZoneInfo("Asia/Kolkata")).strftime("%d %b %Y %I:%M %p")
    with open(NOTES_FILE, "a", encoding="utf-8") as f:
        f.write(f"[{stamp}] {text}\n")
    return "Note saved."


def read_notes():
    if not NOTES_FILE.exists():
        return "You have no notes yet."
    lines = NOTES_FILE.read_text(encoding="utf-8").strip().splitlines()
    if not lines:
        return "You have no notes yet."
    return "\n".join(lines[-10:])


TOOL_FUNCTIONS = {
    "get_current_time": get_current_time,
    "save_note": save_note,
    "read_notes": read_notes,
}

TOOL_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": (
                "Get the current date, day and time. Use this whenever the "
                "user asks about the time, date or day."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "timezone": {
                        "type": "string",
                        "description": (
                            "IANA timezone name, for example Asia/Kolkata. "
                            "Use Asia/Kolkata unless the user names another place."
                        ),
                    }
                },
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "save_note",
            "description": (
                "Save a note or reminder for the user. Use this when the "
                "user asks to note, remember or save something."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "text": {
                        "type": "string",
                        "description": "The note text to save.",
                    }
                },
                "required": ["text"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "read_notes",
            "description": (
                "Read back the user's most recent saved notes. Use this when "
                "the user asks what notes or reminders they have."
            ),
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
]


if __name__ == "__main__":
    print(get_current_time())