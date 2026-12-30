from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ChangedFile:
    """A file that differs from what was committed last."""

    path: str
    at: float | None  # when it was changed, or None when it was deleted
