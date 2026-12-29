"""How strongly each piece of a word is present in a text."""

from collections.abc import Mapping
from typing import TypeAlias

Vector: TypeAlias = Mapping[str, float]
