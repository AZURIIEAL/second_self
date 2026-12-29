from collections.abc import Mapping

from second_self.interfaces.mcp.arguments import optional_text
from second_self.interfaces.mcp.models.tool import Tool
from second_self.interfaces.mcp.models.tool_description import ToolDescription
from second_self.interfaces.mcp.text import briefing_text
from second_self.memory.application.use_cases.brief_agent import BriefAgent


class CurrentWorkTool(Tool):
    def __init__(self, brief: BriefAgent, folder: str) -> None:
        """`folder` is where the agent was started."""
        self._brief = brief
        self._folder = folder

    @property
    def description(self) -> ToolDescription:
        return ToolDescription(
            name="current_work",
            title="What is the developer working on?",
            about=(
                "What the developer is working on right now, across all projects and past sessions: the current work"
                " in detail, other active work, and what they recently stepped away from. Use it at the start of a"
                " session, when asked what they are or were working on, or when a message like 'continue' needs"
                " context you do not have."
            ),
            properties={
                "folder": {
                    "type": "string",
                    "description": "The full path of the project you are in. Leave it out to use the current one.",
                }
            },
        )

    def call(self, given: Mapping[str, object]) -> str:
        return briefing_text(self._brief.execute(optional_text(given, "folder") or self._folder))
