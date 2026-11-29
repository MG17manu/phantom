import difflib
import re

WAKE_WORDS = ("phantom", "fantom", "phantum", "fantum", "phantam")
STOCK = (
    "yes boss",
    "hey boss",
    "at your service boss",
    "going to sleep boss",
    "say phantom to wake me",
    "goodbye boss",
)

_recent = []
_phrases = []


def _norm(text):
    return re.sub(r"[^a-z0-9]", "", text.lower())


def remember(text):
    _recent.append(_norm(text))
    del _recent[:-5]
    for part in re.split(r"[.!?]+", text):
        words = re.findall(r"[A-Za-z0-9]+", part)
        if 2 <= len(words) <= 6:
            _phrases.append(" ".join(words).lower())
    del _phrases[:-12]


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


def strip_echo(text):
    cleaned = text
    for _ in range(3):
        before = cleaned
        for phrase in set(STOCK) | set(_phrases):
            body = r"\W+".join(re.escape(w) for w in phrase.split())
            cleaned = re.sub(r"\W*\b" + body + r"\b\W*$", "", cleaned, flags=re.I)
            cleaned = re.sub(r"^\W*\b" + body + r"\b\W*", "", cleaned, flags=re.I)
        if cleaned == before:
            break
    return cleaned.strip()
