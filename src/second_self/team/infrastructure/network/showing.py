from typing import Final

from second_self.team.domain.errors import Unreachable
from second_self.team.domain.models.member import Member
from second_self.team.domain.models.shown_chat import ShownChat
from second_self.team.domain.models.sight import Sight
from second_self.team.domain.ports.showing import Showing
from second_self.team.infrastructure.network.calling import reach
from second_self.team.infrastructure.network.sight_decoding import chat_in, matches_in, sight_in
from second_self.team.infrastructure.raw import Raw

_LARGEST: Final = 20_000_000  # bytes: a map of everything somebody ever did, or a very long chat
_UNKNOWN: Final = "That is not something to ask here."  # what a door says that is older than this


class NetworkShowing(Showing):
    """Asks the door of another Second Self what it shows of its work."""

    def look(self, member: Member, known: str, reading: bool) -> Sight:
        return sight_in(_see(member, {"what": "look", "known": known, "reading": reading}))

    def chat(self, member: Member, work: str) -> ShownChat:
        return chat_in(_see(member, {"what": "chat", "work": work}))

    def search(self, member: Member, words: str) -> tuple[str, ...]:
        return matches_in(_see(member, {"what": "search", "words": words}))


def _see(member: Member, message: Raw) -> Raw:
    try:
        return reach(member, message, _LARGEST)
    except Unreachable as error:
        if str(error) == _UNKNOWN:
            raise Unreachable(f"The Second Self of {member.name} is too old to show anything. It has to be updated first.") from None
        raise
