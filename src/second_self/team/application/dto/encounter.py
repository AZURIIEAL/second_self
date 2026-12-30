from dataclasses import dataclass

from second_self.team.application.dto.hello import Hello
from second_self.team.application.dto.post_item import PostItem


@dataclass(frozen=True, slots=True)
class Encounter:
    """The answer to a greeting."""

    hello: Hello
    post: tuple[PostItem, ...]
