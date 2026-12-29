from collections.abc import Mapping

from second_self.character.application.use_cases.know_developer import KnowDeveloper
from second_self.interfaces.mcp.models.tool import Tool
from second_self.interfaces.mcp.models.tool_description import ToolDescription
from second_self.interfaces.portrait_text import portrait_text


class AboutDeveloperTool(Tool):
    def __init__(self, know: KnowDeveloper) -> None:
        self._know = know

    @property
    def description(self) -> ToolDescription:
        return ToolDescription(
            name="about_developer",
            title="What is known about the developer?",
            about=(
                "Everything known about how the developer thinks and what they prefer, with their own words as"
                " evidence, including what was noticed but is not sure yet. current_work already tells you what is"
                " sure. Use this before a choice that depends on their taste, and before note_about_developer, to see"
                " whether something is known already."
            ),
            properties={},
        )

    def call(self, given: Mapping[str, object]) -> str:
        return portrait_text(self._know.execute(only_earned=False))
