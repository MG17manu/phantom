import difflib
import re

from phantom.wakeword import WAKE_WORDS

VOCAB = ["goodbye", "bye", "sleep", "shut", "down", "shutdown", "quit", "exit",
         "off", "power", "terminate"]
PLAIN = {"go", "to", "mode", "now", "completely", "fully", "good", "please"}
LEAVE = {"goodbye", "bye"}
SLEEP_SET = {"sleep", "go", "to", "mode", "now"}
OFF_WORDS = {"shutdown", "quit", "exit", "terminate"}
OFF_SET = OFF_WORDS | {"shut", "down", "power", "off", "completely", "fully", "please"}


def _wake_like(word):
    if word in WAKE_WORDS:
        return True
    return len(word) >= 5 and difflib.SequenceMatcher(None, word, "phantom").ratio() >= 0.8


def _canon(word):
    if word in PLAIN or len(word) < 4:
        return word
    match = difflib.get_close_matches(word, VOCAB, n=1, cutoff=0.74)
    return match[0] if match else word


def parse_command(text):
    words = [w for w in re.findall(r"[a-z]+", text.lower()) if not _wake_like(w)]
    if not words:
        return None
    unique = {_canon(w) for w in words}
    if unique <= (LEAVE | {"good"}) and unique & LEAVE:
        return "exit"
    if unique <= SLEEP_SET and "sleep" in unique:
        return "sleep"
    if unique <= OFF_SET and (
        unique & OFF_WORDS or {"shut", "down"} <= unique or {"power", "off"} <= unique
    ):
        return "shutdown"
    return None
