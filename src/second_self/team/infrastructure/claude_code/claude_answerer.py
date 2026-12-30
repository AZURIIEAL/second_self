from collections.abc import Callable, Collection, Mapping
from typing import Final

from second_self.team.domain.models.task import Task
from second_self.team.domain.ports.answerer import Answerer
from second_self.team.domain.ports.reading import Reading
from second_self.team.infrastructure.claude_code.claude_reading import ClaudeReading
from second_self.team.infrastructure.claude_code.instructions import ROLE, SCHEMA, request
from second_self.team.infrastructure.claude_code.no_reading import NoReading

_MODEL: Final = "sonnet"
_ALONE: Final = (
    "--print", "--verbose", "--output-format", "stream-json", "--model", _MODEL, "--no-session-persistence",
    "--restricted",  # reads inside its folder, and nowhere else
    "--permission-mode", "dontAsk",  # whatever would need a permission is refused
    "--strict-mcp-config",  # it is connected to nothing, not even to this memory
    "--setting-sources", "", "--disable-slash-commands",  # no settings, hooks or skills of the developer or the project
)  # fmt: skip

_ONLY_THE_TASK: Final = {
    "CLAUDE_CODE_DISABLE_CLAUDE_MDS": "1",  # a project's own instructions for agents are not meant for this one
    "CLAUDE_CODE_DISABLE_GIT_INSTRUCTIONS": "1",
}


class ClaudeAnswerer(Answerer):
    """The Claude Code of the developer, with nothing in its hands but a way to read one folder."""

    def __init__(
        self,
        find_program: Callable[[], str | None],
        environment: Callable[[], Mapping[str, str]],
        personal: Callable[[], Collection[str]],
        role: str = ROLE,
    ) -> None:
        """`personal` is what must never be in an answer, such as the developer's own address."""
        self._find_program = find_program
        self._environment = environment
        self._personal = personal
        self._role = role

    def begin(self, task: Task) -> Reading:
        program = self._find_program()
        if program is None:
            return NoReading("Claude Code was not found on this computer.")
        tools = "Read,Grep,Glob" if task.version else ""
        command = [program, *_ALONE, "--tools", tools, "--system-prompt", self._role, "--json-schema", SCHEMA]
        environment = {**self._environment(), **_ONLY_THE_TASK}
        try:
            return ClaudeReading(command, request(task), task.folder, environment, task.longest, self._personal())
        except OSError as error:
            return NoReading(f"Claude Code could not be started: {error}")
