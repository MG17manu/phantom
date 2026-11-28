from datetime import datetime
from zoneinfo import ZoneInfo


def get_current_time(timezone="Asia/Kolkata"):
    try:
        now = datetime.now(ZoneInfo(timezone))
    except Exception:
        return f"Unknown timezone: {timezone}"
    return now.strftime("%A, %d %B %Y, %I:%M %p") + f" ({timezone})"


TOOL_FUNCTIONS = {
    "get_current_time": get_current_time,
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
    }
]


if __name__ == "__main__":
    print(get_current_time())