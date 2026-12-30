import json
import ssl
from collections.abc import Sequence
from typing import Final

from second_self.team.application.use_cases.find_key import INVITED
from second_self.team.domain.errors import Unreachable
from second_self.team.domain.models.greeting import Greeting
from second_self.team.domain.models.ids import LetterId
from second_self.team.domain.models.invitation import Invitation
from second_self.team.domain.models.meeting import Meeting
from second_self.team.domain.models.member import Member
from second_self.team.domain.models.question import Question
from second_self.team.domain.models.reply import Reply
from second_self.team.domain.models.welcome import Welcome
from second_self.team.domain.ports.colleagues import Colleagues
from second_self.team.domain.services.calling_names import plain_name
from second_self.team.infrastructure.network.addresses import find_computer, is_near
from second_self.team.infrastructure.network.decoding import greeting_in, introduction_in, letters_in, reply_in
from second_self.team.infrastructure.raw import Raw, items, mapping, number, text
from second_self.team.infrastructure.network.secure_line import call

_PATIENCE: Final = 4.0  # seconds: on the same network an answer comes at once
_LONGEST_WAIT: Final = 900  # seconds, whatever the other side asks for
_LARGEST: Final = 1_000_000  # bytes of one message


class NetworkColleagues(Colleagues):
    """Talks to the door of another Second Self: one message there, one or two back, and the line is closed."""

    def join(self, invitation: Invitation, me: Greeting) -> Welcome:
        line = _open(invitation.address, invitation.port, INVITED, invitation.secret)
        found = _talk(line, {"what": "join", "hello": _said(me)})
        host = introduction_in(mapping(found.get("host")), invitation.address)
        if host is None:
            raise Unreachable("What came back made no sense.")
        others = [introduction_in(mapping(other)) for other in items(found.get("others"))]
        return Welcome(text(found.get("group")), host, tuple(other for other in others if other))

    def greet(self, member: Member, me: Greeting) -> Meeting:
        found = _reach(member, {"what": "greet", "hello": _said(me)})
        return Meeting(greeting_in(mapping(found.get("hello"))), letters_in(found.get("post"), member))

    def received(self, member: Member, letters: Sequence[LetterId]) -> None:
        _reach(member, {"what": "received", "letters": list(letters)})

    def ask(self, member: Member, question: Question) -> Reply:
        asked = {"id": question.id, "project": question.project, "question": question.text, "branch": question.branch}
        return reply_in(_reach(member, {"what": "ask", "asked": asked}))

    def part(self, member: Member) -> None:
        _reach(member, {"what": "part"})


def _said(greeting: Greeting) -> dict[str, object]:
    return {
        "name": greeting.name,
        "computer": greeting.computer,
        "port": greeting.port,
        "projects": list(greeting.projects),
        "rule": greeting.rule.value,
    }


def _reach(member: Member, message: Raw) -> Raw:
    """Where they were last, or else wherever the computer with their name is now."""
    try:
        line = _open(member.address, member.port, member.id, member.key)
    except Unreachable as where_they_were:
        moved_to = find_computer(member.computer)
        if moved_to is None or moved_to == member.address:
            raise
        try:
            line = _open(moved_to, member.port, member.id, member.key)
        except Unreachable:
            raise where_they_were from None  # it says more, such as that they do not know us any more
    return _talk(line, message)  # never twice: a question that broke off may have been answered


def _open(address: str, port: int, who: str, key: bytes) -> ssl.SSLSocket:
    if not is_near(address):
        raise Unreachable("That is not on this network.")
    try:
        return call(address, port, who, key, _PATIENCE)
    except ssl.SSLError as error:
        raise Unreachable("They do not know this computer, or not any more.") from error
    except OSError as error:
        raise Unreachable("Nobody is there. Their computer or their Second Self may be off.") from error


def _talk(line: ssl.SSLSocket, message: Raw) -> Raw:
    try:
        with line, line.makefile("rb") as incoming:
            line.sendall(json.dumps(message, ensure_ascii=False).encode() + b"\n")
            found = _message(incoming.readline(_LARGEST))
            if patience := number(found.get("wait")):
                line.settimeout(min(patience, _LONGEST_WAIT))
                found = _message(incoming.readline(_LARGEST))
    except TimeoutError as error:
        raise Unreachable("No answer came.") from error
    except OSError as error:
        raise Unreachable("The line broke before the answer came.") from error
    if "error" in found:
        raise Unreachable(plain_name(text(found.get("error")), 200) or "It failed there.")
    return found


def _message(line: bytes) -> Raw:
    if not line:
        raise Unreachable("The line broke before the answer came.")
    try:
        return mapping(json.loads(line))
    except ValueError:
        raise Unreachable("What came back made no sense.") from None
