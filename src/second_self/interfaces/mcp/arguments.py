"""Read what an agent passed to a tool."""

from collections.abc import Mapping

from second_self.interfaces.mcp.errors import ToolRefused


def required_text(given: Mapping[str, object], name: str) -> str:
    value = optional_text(given, name)
    if value is None:
        raise ToolRefused(f"'{name}' is needed, as text.")
    return value


def optional_text(given: Mapping[str, object], name: str) -> str | None:
    value = given.get(name)
    if value is None or value == "":
        return None
    if not isinstance(value, str):
        raise ToolRefused(f"'{name}' has to be text.")
    return value.strip() or None
