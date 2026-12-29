from collections.abc import Mapping

from second_self.interfaces.mcp.arguments import required_text
from second_self.interfaces.mcp.models.tool import Tool
from second_self.interfaces.mcp.models.tool_description import ToolDescription
from second_self.interfaces.mcp.text import recalled_text
from second_self.memory.application.use_cases.recall_work import RecallWork


class RecallWorkTool(Tool):
    def __init__(self, recall: RecallWork) -> None:
        self._recall = recall

    @property
    def description(self) -> ToolDescription:
        return ToolDescription(
            name="recall_work",
            title="Recall one piece of work",
            about=(
                "Read one piece of work from start to end: every message, what came of it, and the files that were"
                " changed. Use it after current_work or search_memory, when you need the details or the reasons."
                " The work then counts as fresh in the developer's mind again, so only recall what they asked about."
            ),
            properties={
                "id": {
                    "type": "string",
                    "description": "The id of a piece of work or of a message in it. That message is told in full.",
                }
            },
            required=("id",),
            only_reads=False,  # it notes that this work was looked back at
        )

    def call(self, given: Mapping[str, object]) -> str:
        return recalled_text(self._recall.execute(required_text(given, "id")))
