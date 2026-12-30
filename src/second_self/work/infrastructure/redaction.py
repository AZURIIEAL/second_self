"""Remove credentials from text before it is stored.

This runs on everything that enters the database. It prefers removing too much:
a lost word costs little, a stored password costs a lot.
"""

import re

MASK = "[secret removed]"

_WHOLE = [
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?(?:-----END [A-Z ]*PRIVATE KEY-----|\Z)", re.S),
    re.compile(r"\beyJ[\w-]{8,}\.[\w-]{8,}\.[\w-]*"),  # JWT
    re.compile(r"\b(?:sk|pk|rk)[-_][\w-]{16,}"),  # OpenAI, Anthropic, Stripe
    re.compile(r"\bgh[pousr]_\w{20,}|\bgithub_pat_\w{20,}|\bglpat-[\w-]{16,}"),
    re.compile(r"\bhf_\w{20,}|\bnpm_\w{20,}|\bxox[a-z]-[\w-]{10,}"),
    re.compile(r"\bA(?:KIA|SIA)[A-Z0-9]{16}\b|\bAIza[\w-]{30,}"),
]
_BEARER = re.compile(r"(?i)\b(bearer|basic)\s+[\w.~+/=-]{12,}")
_URL_LOGIN = re.compile(r"(\b[a-z][a-z0-9+.-]*://)[^\s/@:]*:[^\s/@]+@", re.I)
_ASSIGNED = re.compile(
    r"""(?ix)
    \b([\w-]*(?:password|passwd|pwd|secret|token|api[_-]?key|access[_-]?key|private[_-]?key)[\w-]*)
    (["'*_`]*+\s*(?:=|:|\bis\b)[*_`]*+\s*+)  # Markdown may stand in between, as in **Password:** and `token`:
    (?!\[secret\ removed\])
    (?!(?:the|an?|they|it|this|that|these|those|because|not|no|never|only|in|on|to|from)\b)  # a sentence goes on
    ("[^"\n]+"|'[^'\n]+'|[^\s,;]+)
    """
)
# Long unbroken strings that mix cases and digits are keys far more often than words.
_DENSE = re.compile(r"(?<![\w/\\.-])(?=[\w+=-]*[a-z])(?=[\w+=-]*[A-Z])(?=[\w+=-]*\d)[\w+=-]{32,}(?![\w/\\.])")


def redact_and_count(text: str) -> tuple[str, int]:
    """Also how many were taken out this time."""
    clean = redact(text)
    return clean, clean.count(MASK) - text.count(MASK)


def redact(text: str) -> str:
    for pattern in _WHOLE:
        text = pattern.sub(MASK, text)
    text = _BEARER.sub(lambda m: f"{m[1]} {MASK}", text)
    text = _URL_LOGIN.sub(lambda m: f"{m[1]}{MASK}@", text)
    text = _ASSIGNED.sub(lambda m: f"{m[1]}{m[2]}{MASK}", text)
    return _DENSE.sub(MASK, text)
