from dataclasses import dataclass

from second_self.team.application.dto.acquaintance import Acquaintance


@dataclass(frozen=True, slots=True, kw_only=True)
class PostItem:
    """Something that was kept for somebody: a late answer, or somebody new."""

    id: str
    question: str = ""  # in their log
    state: str = ""
    text: str = ""
    looked: tuple[str, ...] = ()
    correction: bool = False
    acquaintance: Acquaintance | None = None
