from collections.abc import Mapping

from second_self.character.application.use_cases.note_trait import NoteTrait
from second_self.interfaces.mcp.arguments import optional_text, required_text
from second_self.interfaces.mcp.models.tool import Tool
from second_self.interfaces.mcp.models.tool_description import ToolDescription
from second_self.interfaces.portrait_text import trait_line


class NoteAboutDeveloperTool(Tool):
    def __init__(self, note: NoteTrait) -> None:
        self._note = note

    @property
    def description(self) -> ToolDescription:
        return ToolDescription(
            name="note_about_developer",
            title="Note something about the developer",
            about=(
                "Note a lasting taste, habit or way of deciding that the developer showed in their own words, such as"
                " 'prefers proven tools over new ones'. Use it when they correct how you work, or choose for a reason"
                " that would hold in any project. Do not use it for decisions about one project, for moods, or for"
                " anything private that has nothing to do with work. It counts as known only after several sessions."
            ),
            properties={
                "statement": {"type": "string", "description": "What is true of them, in one short sentence."},
                "quote": {
                    "type": "string",
                    "description": "Their exact words that show it, copied from their message, typing mistakes included."
                    " Something they decided is quoted as 'question → picked'.",
                },
                "known": {"type": "string", "description": "The id of a known trait, when this is more evidence for it."},
            },
            required=("statement", "quote"),
            only_reads=False,
        )

    def call(self, given: Mapping[str, object]) -> str:
        trait = self._note.execute(
            required_text(given, "statement"), required_text(given, "quote"), optional_text(given, "known")
        )
        return f"Noted: {trait_line(trait)}"
