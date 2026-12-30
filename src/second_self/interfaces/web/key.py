"""The key to the page. Every start makes a new one, and only who was handed it can use the page.

A chat can change files, so it is not enough that a visitor comes from this machine: other
programs and other pages do too.
"""

import json
import os
import secrets
from pathlib import Path


def new_key() -> str:
    return secrets.token_urlsafe(24)


def fits(shown: str, key: str) -> bool:
    return secrets.compare_digest(shown.encode(), key.encode())  # takes as long for a near miss as for nonsense


def keep_key(file: Path, port: int, key: str) -> None:
    """Remember it, so that the page can be opened again while it runs."""
    file.unlink(missing_ok=True)
    with os.fdopen(os.open(file, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w", encoding="utf-8") as kept:
        json.dump({"port": port, "key": key}, kept)


def kept_key(file: Path, port: int) -> str | None:
    try:
        found: object = json.loads(file.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    key = found.get("key") if isinstance(found, dict) and found.get("port") == port else None
    return key if isinstance(key, str) else None
