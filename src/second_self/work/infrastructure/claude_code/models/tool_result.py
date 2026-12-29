from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ToolResult:
    """How something the agent did turned out."""

    call_id: str
    failed: bool
