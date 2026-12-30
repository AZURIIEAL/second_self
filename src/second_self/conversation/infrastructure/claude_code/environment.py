from collections.abc import Mapping
from typing import Final

# When Second Self is itself started by an agent, these describe that agent and not the one that is started here.
_OF_ANOTHER: Final = ("CLAUDECODE", "CLAUDE_PID", "CLAUDE_EFFORT", "CLAUDE_AGENT_SDK_VERSION")
_OF_ANOTHER_SESSION: Final = ("ENTRYPOINT", "SESSION", "CHILD_SESSION", "SSE_PORT", "MESSAGING")
_HERE: Final = {
    "CLAUDE_CODE_ENTRYPOINT": "second-self",  # noted with each message, so that it can be counted
    # Wait for what it connects to. Without this the first answer comes before it was told about the developer.
    "MCP_CONNECTION_NONBLOCKING": "0",
}


def fresh_environment(inherited: Mapping[str, str]) -> dict[str, str]:
    """What a new Claude Code should find around it."""
    kept = {name: value for name, value in inherited.items() if not _is_of_another(name)}
    return kept | _HERE


def _is_of_another(name: str) -> bool:
    ours = name.removeprefix("CLAUDE_CODE_")
    return name in _OF_ANOTHER or (ours != name and ours.startswith(_OF_ANOTHER_SESSION))
