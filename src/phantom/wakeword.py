import re
import time

WAKE_WORDS = ("phantom", "fantom", "phantum", "fantum", "phantam", "hantom",
              "antom", "phanton", "fanton", "phantem", "pantom", "phantoms")
AWAKE_SECONDS = 30

PATTERN = re.compile(r"\b(" + "|".join(WAKE_WORDS) + r")\b[,.!?:;\s]*")

_awake_until = 0.0


def check_wake(text):
    global _awake_until
    now = time.time()
    match = PATTERN.search(text.lower())
    if match:
        _awake_until = now + AWAKE_SECONDS
        return (text[: match.start()] + " " + text[match.end():]).strip()
    if now < _awake_until:
        return text
    return None


def is_awake():
    return time.time() < _awake_until


def go_to_sleep():
    global _awake_until
    _awake_until = 0.0


def has_wake_word(text):
    return bool(PATTERN.search(text.lower()))
