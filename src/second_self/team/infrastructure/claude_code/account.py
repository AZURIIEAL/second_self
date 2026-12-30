import json
from pathlib import Path

from second_self.team.infrastructure.raw import mapping, text


def account_address(settings: Path) -> str:
    """The address Claude Code is logged in with. It tells it to every agent, so it has to be kept out of answers."""
    try:
        found: object = json.loads(settings.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return ""
    return text(mapping(mapping(found).get("oauthAccount")).get("emailAddress"))
