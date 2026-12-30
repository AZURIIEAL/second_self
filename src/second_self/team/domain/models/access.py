from collections.abc import Iterable
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Access:
    """Which projects others may ask about. All of them, except the locked ones."""

    locked: frozenset[str]

    def allows(self, project: str) -> bool:
        return project not in self.locked

    def open_among(self, projects: Iterable[str]) -> list[str]:
        return [project for project in projects if self.allows(project)]
