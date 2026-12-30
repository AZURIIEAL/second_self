"""Look into JSON of which nothing is certain."""

from collections.abc import Mapping
from typing import TypeAlias

Raw: TypeAlias = Mapping[str, object]


def mapping(value: object) -> Raw:
    return value if isinstance(value, dict) else {}


def mappings(value: object) -> list[Raw]:
    return [mapping(item) for item in value] if isinstance(value, list) else []


def text(value: object) -> str:
    return value if isinstance(value, str) else ""
