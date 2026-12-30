from collections.abc import Mapping

from second_self.interfaces.arguments import optional_text, required_text
from second_self.interfaces.mcp.models.tool import Tool
from second_self.interfaces.mcp.models.tool_description import ToolDescription
from second_self.interfaces.team_text import answer_text
from second_self.team.application.use_cases.ask_colleague import AskColleague


class AskTeamTool(Tool):
    def __init__(self, ask: AskColleague) -> None:
        self._ask = ask

    @property
    def description(self) -> ToolDescription:
        return ToolDescription(
            name="ask_team",
            title="Ask the agent of a colleague",
            about=(
                "Ask the agent of a colleague about one of their projects. It looks in their memory and their committed"
                " code, and answers without disturbing them, usually within a minute. It knows why things were built the"
                " way they are, and what is unfinished. Ask one clear question, with what you want to do, because it cannot"
                " ask you back. What you write is read on another computer, so leave out anything private and any key."
            ),
            properties={
                "person": {"type": "string", "description": "Who to ask, as team names them."},
                "project": {"type": "string", "description": "The project, as team names it."},
                "question": {"type": "string", "description": "The question, with what you want to do with the answer."},
                "branch": {"type": "string", "description": "The branch to look at. Leave it out for what they are on now."},
            },
            required=("person", "project", "question"),
            only_reads=False,  # both sides write it down
            stays_here=False,
        )

    def call(self, given: Mapping[str, object]) -> str:
        return answer_text(
            self._ask.execute(
                required_text(given, "person"),
                required_text(given, "project"),
                required_text(given, "question"),
                optional_text(given, "branch") or "",
            )
        )
