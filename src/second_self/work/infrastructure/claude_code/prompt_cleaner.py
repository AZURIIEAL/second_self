"""Find what the developer typed inside everything the editor wraps around it."""

import re

from second_self.work.domain.services.paths import normalise_path
from second_self.work.infrastructure.redaction import redact

_WRAPPERS = re.compile(
    r"<(ide_opened_file|ide_selection|ide_diagnostics|system-reminder|local-command-\w+|command-message)\b[^>]*>.*?</\1>",
    re.S,
)
_COMMAND = re.compile(r"<command-name>\s*/?([^<]*?)\s*</command-name>", re.S)
_COMMAND_ARGS = re.compile(r"<command-args>(.*?)</command-args>", re.S)
_OPENED_FILE = re.compile(r"<ide_opened_file>The user opened the file (.+?) in the IDE", re.S)
_PASTE = re.compile(r"<pasted_content\b[^>]*>(.*?)</pasted_content[^>]*>", re.S)
_INTERRUPTED = re.compile(r"^\s*\[Request interrupted by user[^\]]*\]\s*$")


def clean_prompt(raw: str) -> str:
    """What the developer typed, or nothing when the message was automatic."""
    command = _COMMAND.search(raw)
    args = _COMMAND_ARGS.search(raw)
    text = _WRAPPERS.sub(" ", raw)
    text = _PASTE.sub(lambda m: f" {redact(m[1])[:600]} ", text)  # cut last, or half a key could stay
    if command:
        text = f"/{command[1]} {args[1] if args else ''}"
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    return "" if _INTERRUPTED.match(text) else text


def opened_files(raw: str) -> list[str]:
    """The files the editor said were open."""
    return [normalise_path(path) for path in _OPENED_FILE.findall(raw)]
