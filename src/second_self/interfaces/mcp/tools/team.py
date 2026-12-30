from collections.abc import Mapping

from second_self.interfaces.mcp.models.tool import Tool
from second_self.interfaces.mcp.models.tool_description import ToolDescription
from second_self.interfaces.team_text import colleagues_text
from second_self.team.application.use_cases.see_colleagues import SeeColleagues


class TeamTool(Tool):
    def __init__(self, colleagues: SeeColleagues) -> None:
        self._colleagues = colleagues

    @property
    def description(self) -> ToolDescription:
        return ToolDescription(
            name="team",
            title="Who can be asked about what?",
            about=(
                "The colleagues of the developer whose agents you can ask, whether they are online, and which of their"
                " projects are open to questions. It also tells answers and corrections that came in later. Use it before"
                " ask_team when you do not know who built something."
            ),
            properties={},
            only_reads=False,  # it notes that the news was told
            stays_here=False,
        )

    def call(self, given: Mapping[str, object]) -> str:
        return colleagues_text(self._colleagues.execute())
