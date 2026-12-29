from dataclasses import dataclass
from typing import TypeAlias

from second_self.work.domain.models.choice import Choice
from second_self.work.infrastructure.claude_code.models.text_block import TextBlock
from second_self.work.infrastructure.claude_code.models.tool_call import ToolCall
from second_self.work.infrastructure.claude_code.models.tool_result import ToolResult

Block: TypeAlias = TextBlock | ToolCall | ToolResult


@dataclass(frozen=True, slots=True)
class Record:
    """One line of a Claude Code history file."""

    kind: str
    id: str
    timestamp: str | None
    folder: str
    branch: str
    blocks: tuple[Block, ...]
    choices: tuple[Choice, ...]  # made by the developer when the agent asked
    title: str  # set only on the line that names the session
    is_prompt: bool  # typed by the developer, not by a machine
    is_side_task: bool  # written by an agent's helper, not in the main conversation

    @property
    def text(self) -> str:
        return "\n".join(block.text for block in self.blocks if isinstance(block, TextBlock))
