import os
from collections.abc import Callable, Mapping, Sequence
from typing import Final

from second_self.conversation.application.errors import ConversationError
from second_self.conversation.domain.models.ids import SessionId
from second_self.conversation.domain.models.mode import Mode
from second_self.conversation.domain.ports.assistant import Assistant
from second_self.conversation.domain.ports.line import Line
from second_self.conversation.domain.ports.listener import Listener
from second_self.conversation.infrastructure.claude_code.line import ClaudeCodeLine

# "manual" and "default" are the same: only the command line has this name for it.
_MODES: Final = {Mode.AUTO: "auto", Mode.ASK: "manual", Mode.PLAN: "plan"}
_TALK: Final = (
    "--print", "--verbose", "--input-format", "stream-json", "--output-format", "stream-json",
    "--include-partial-messages", "--permission-prompt-tool", "stdio",
)  # fmt: skip
# When Second Self is itself started by an agent, these describe that agent and not the chat.
_OF_ANOTHER: Final = ("CLAUDECODE", "CLAUDE_PID", "CLAUDE_EFFORT", "CLAUDE_AGENT_SDK_VERSION")
_OF_ANOTHER_SESSION: Final = ("ENTRYPOINT", "SESSION", "CHILD_SESSION", "SSE_PORT", "MESSAGING")
_HERE: Final = {
    "CLAUDE_CODE_ENTRYPOINT": "second-self",  # noted with each message, so that it can be counted
    # Wait for what it connects to. Without this the first answer comes before it was told about the developer.
    "MCP_CONNECTION_NONBLOCKING": "0",
}


class ClaudeCode(Assistant):
    """The Claude Code of the developer, with their own login and settings."""

    def __init__(self, find_program: Callable[[], str | None], more: Sequence[str] = ()) -> None:
        self._find_program = find_program
        self._more = more

    def open(self, folder: str, mode: Mode, session: SessionId | None, copy: bool, listener: Listener) -> Line:
        program = self._find_program()
        if program is None:
            raise ConversationError("Claude Code was not found on this computer. Install it first, then try again.")
        going_on = [f"--resume={session}", *(["--fork-session"] if copy else [])] if session else []
        command = [program, *_TALK, "--permission-mode", _MODES[mode], *going_on, *self._more]
        try:
            return ClaudeCodeLine(command, folder, _environment(os.environ), listener)
        except OSError as error:
            raise ConversationError(f"Claude Code could not be started: {error}") from error


def _environment(inherited: Mapping[str, str]) -> dict[str, str]:
    kept = {name: value for name, value in inherited.items() if not _is_of_another(name)}
    return kept | _HERE


def _is_of_another(name: str) -> bool:
    ours = name.removeprefix("CLAUDE_CODE_")
    return name in _OF_ANOTHER or (ours != name and ours.startswith(_OF_ANOTHER_SESSION))
