from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ProjectSummary:
    """One project at a glance."""

    path: str
    warmth: float  # 0 to 1
