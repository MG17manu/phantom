import difflib
import re

WAKE_WORDS = ("phantom", "fantom", "phantum", "fantum", "phantam")

_recent = []


def _norm(text):
    return re.sub(r"[^a-z0-9]", "", text.lower())


def remember(text):
    _recent.append(_norm(text))
    del _recent[:-5]


def is_echo(text):
    heard = _norm(text)
    needed = 10 if any(w in heard for w in WAKE_WORDS) else 6
    if len(heard) < needed:
        return False
    for spoken in _recent:
        matcher = difflib.SequenceMatcher(None, heard, spoken)
        match = matcher.find_longest_match(0, len(heard), 0, len(spoken))
        if match.size >= 0.7 * len(heard):
            return True
    return False
