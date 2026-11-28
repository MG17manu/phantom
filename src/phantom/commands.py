import re

from phantom.wakeword import WAKE_WORDS

EXIT_SET = {"goodbye", "good", "bye", "exit", "quit"}
SLEEP_SET = {"sleep", "go", "to", "mode", "now"}


def parse_command(text):
    words = [w for w in re.findall(r"[a-z]+", text.lower()) if w not in WAKE_WORDS]
    if not words:
        return None
    unique = set(words)
    if unique <= EXIT_SET and unique != {"good"}:
        return "exit"
    if unique <= SLEEP_SET and "sleep" in unique:
        return "sleep"
    return None
