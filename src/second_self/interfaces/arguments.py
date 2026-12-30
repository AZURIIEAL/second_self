"""Read named values that came from outside."""

from collections.abc import Mapping


class WrongValue(Exception):
    """What was passed cannot be used. The message says why."""


def required_text(given: Mapping[str, object], name: str) -> str:
    value = optional_text(given, name)
    if value is None:
        raise WrongValue(f"'{name}' is needed, as text.")
    return value


def optional_text(given: Mapping[str, object], name: str) -> str | None:
    value = given.get(name)
    if value is None or value == "":
        return None
    if not isinstance(value, str):
        raise WrongValue(f"'{name}' has to be text.")
    return value.strip() or None
