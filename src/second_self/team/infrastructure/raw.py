"""Look into JSON from another computer, of which nothing is certain."""

from collections.abc import Mapping
from typing import TypeAlias

Raw: TypeAlias = Mapping[str, object]


def mapping(value: object) -> Raw:
    return value if isinstance(value, dict) else {}


def items(value: object) -> list[object]:
    return value if isinstance(value, list) else []


def text(value: object) -> str:
    return value if isinstance(value, str) else ""


def number(value: object) -> int:
    return value if isinstance(value, int) and not isinstance(value, bool) else 0


def texts(value: object) -> tuple[str, ...]:
    return tuple(item for item in items(value) if isinstance(item, str))
