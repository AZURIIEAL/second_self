from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Diff:
    """How a file changes. Every line starts with '+', '-' or a space. Long ones are cut, the counts are not."""

    lines: tuple[str, ...]
    added: int
    removed: int
