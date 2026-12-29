from collections.abc import Mapping

from second_self.interfaces.mcp.arguments import optional_text, required_text
from second_self.interfaces.mcp.models.tool import Tool
from second_self.interfaces.mcp.models.tool_description import ToolDescription
from second_self.interfaces.mcp.text import found_text
from second_self.memory.application.use_cases.search_memory import SearchMemory


class SearchMemoryTool(Tool):
    def __init__(self, search: SearchMemory) -> None:
        self._search = search

    @property
    def description(self) -> ToolDescription:
        return ToolDescription(
            name="search_memory",
            title="Find past work",
            about=(
                "Search everything the developer has worked on in any project, however long ago: what they asked,"
                " what was decided and why, what was changed. Use it before asking them to explain something again,"
                " and before saying you do not know about earlier work. It matches words, not meaning, so use the"
                " telling words, and try others when the first do not fit."
            ),
            properties={
                "question": {"type": "string", "description": "The words to look for, such as 'stripe refunds why'."},
                "project": {"type": "string", "description": "Only look in projects with this in their name."},
            },
            required=("question",),
        )

    def call(self, given: Mapping[str, object]) -> str:
        question = required_text(given, "question")
        return found_text(question, self._search.execute(question, optional_text(given, "project")))
