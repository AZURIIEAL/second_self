"""Take out what an answer would tell about the developer and the computer it was made on.

Claude Code tells every agent who is logged in, and where it runs. There is no switch to leave that
out. The answering agent is asked to keep it to itself, but asking is not enough: whoever asks a
question is somebody else.
"""

import re
from base64 import b64encode
from collections.abc import Collection
from pathlib import Path
from typing import Final

_HIDDEN: Final = "[left out]"
_SLASH: Final = r"[\\/]+"
_TELLING: Final = 6  # letters: something shorter turns up by chance
_ANY_HOME: Final = re.compile(rf"\b[a-z]:{_SLASH}users{_SLASH}[^\\/\s`\"'<>|]+", re.I)  # also in its short form, such as ADALOV~1
_ANYBODY: Final = frozenset({"administrator", "developer"})  # names of accounts that are also ordinary words


def without_traces(text: str, folder: str, personal: Collection[str]) -> str:
    text = re.sub(f"{_path(folder)}(?:{_SLASH})?", "", text, flags=re.I)
    text = _ANY_HOME.sub("~", re.sub(_path(str(Path.home())), "~", text, flags=re.I))
    account = Path.home().name
    if len(account) >= _TELLING and account.lower() not in _ANYBODY:
        # In front of a slash it is where a repository lives: the account there often has the same name, and it is no secret.
        text = re.sub(rf"\b{re.escape(account)}\b(?!/\w)", _HIDDEN, text, flags=re.I)
    for detail in filter(None, personal):
        text = re.sub(re.escape(detail), _HIDDEN, text, flags=re.I)
    return text


def gives_away(text: str, personal: Collection[str]) -> bool:
    """Is one of these still in there, but spelled out, turned around or encoded? Nobody writes it like that by chance."""
    letters = _letters_of(text)
    for detail in filter(None, personal):
        name = _letters_of(detail.split("@")[0])
        encoded = b64encode(detail.encode()).decode().rstrip("=")[:-1]
        if len(name) >= _TELLING and (name in letters or name[::-1] in letters):
            return True
        if encoded in text or detail.encode().hex() in letters:
            return True
    return False


def _letters_of(text: str) -> str:
    return "".join(letter for letter in text.lower() if letter.isalnum())


def _path(path: str) -> str:
    """However it is written: C:\\Users\\me, C:/Users/me, C:\\\\Users\\\\me or /c/Users/me."""
    parts = [part for part in re.split(r"[\\/]", path) if part]
    if parts and re.fullmatch(r"[a-zA-Z]:", parts[0]):
        drive = parts[0][0]
        return f"(?:{drive}:|(?:/mnt)?/{drive}){_SLASH}" + _SLASH.join(map(re.escape, parts[1:]))
    return "/" + "/+".join(map(re.escape, parts))
