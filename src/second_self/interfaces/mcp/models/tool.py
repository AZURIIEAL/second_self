from collections.abc import Mapping
from typing import Protocol

from second_self.interfaces.mcp.models.tool_description import ToolDescription


class Tool(Protocol):
    """Something an agent can ask of this memory."""

    @property
    def description(self) -> ToolDescription: ...

    def call(self, given: Mapping[str, object]) -> str:
        """The answer as text. Raises ToolRefused when it cannot be given."""
        ...
