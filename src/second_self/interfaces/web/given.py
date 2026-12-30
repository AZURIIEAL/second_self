"""Read what the page sent along."""

from collections.abc import Mapping
from typing import TypeAlias

from second_self.interfaces.arguments import WrongValue, required_text

Given: TypeAlias = Mapping[str, object]


def yes_or_no(given: Given, name: str) -> bool:
    value = given.get(name)
    if not isinstance(value, bool):
        raise WrongValue(f"'{name}' has to be true or false.")
    return value


def whole_number(given: Given, name: str) -> int:
    value = required_text(given, name)
    if not value.isdecimal():
        raise WrongValue(f"'{name}' has to be a number.")
    return int(value)
