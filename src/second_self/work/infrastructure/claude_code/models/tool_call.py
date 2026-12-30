from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ToolCall:
    """Something the agent did."""

    id: str
    name: str
    path: str  # the file it worked on, or empty
    command: str | None  # the shell command it ran
    about: str = ""  # what the agent says the step is for
