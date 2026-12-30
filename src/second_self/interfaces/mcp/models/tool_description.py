from collections.abc import Mapping
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ToolDescription:
    """What an agent is told about a tool, which is all it has to decide when to use it."""

    name: str
    title: str
    about: str
    properties: Mapping[str, Mapping[str, object]]  # JSON Schema for each argument
    required: tuple[str, ...] = ()
    only_reads: bool = True
    stays_here: bool = True  # False: it talks to other computers

    def as_json(self) -> dict[str, object]:
        return {
            "name": self.name,
            "title": self.title,
            "description": self.about,
            "inputSchema": {
                "type": "object",
                "properties": dict(self.properties),
                "required": list(self.required),
                "additionalProperties": False,
            },
            # Nothing is ever deleted.
            "annotations": {
                "readOnlyHint": self.only_reads,
                "destructiveHint": False,
                "openWorldHint": not self.stays_here,
            },
        }
