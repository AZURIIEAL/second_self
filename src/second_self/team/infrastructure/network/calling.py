"""Call the door of another Second Self: one message there, one or two back, and the line is closed."""

import json
import ssl
from typing import Final

from second_self.team.domain.errors import Unreachable
from second_self.team.domain.models.member import Member
from second_self.team.domain.services.calling_names import plain_name
from second_self.team.infrastructure.network.addresses import find_computer, is_near
from second_self.team.infrastructure.network.secure_line import call
from second_self.team.infrastructure.raw import Raw, mapping, number, text

_PATIENCE: Final = 4.0  # seconds: on the same network an answer comes at once
_LONGEST_WAIT: Final = 900  # seconds, whatever the other side asks for
_LARGEST: Final = 1_000_000  # bytes of one message


def reach(member: Member, message: Raw, largest: int = _LARGEST) -> Raw:
    """Where they were last, or else wherever the computer with their name is now."""
    try:
        line = open_line(member.address, member.port, member.id, member.key)
    except Unreachable as where_they_were:
        moved_to = find_computer(member.computer)
        if moved_to is None or moved_to == member.address:
            raise
        try:
            line = open_line(moved_to, member.port, member.id, member.key)
        except Unreachable:
            raise where_they_were from None  # it says more, such as that they do not know us any more
    return talk(line, message, largest)  # never twice: a question that broke off may have been answered


def open_line(address: str, port: int, who: str, key: bytes) -> ssl.SSLSocket:
    if not is_near(address):
        raise Unreachable("That is not on this network.")
    try:
        return call(address, port, who, key, _PATIENCE)
    except ssl.SSLError as error:
        raise Unreachable("They do not know this computer, or not any more.") from error
    except OSError as error:
        raise Unreachable("Nobody is there. Their computer or their Second Self may be off.") from error


def talk(line: ssl.SSLSocket, message: Raw, largest: int = _LARGEST) -> Raw:
    try:
        with line, line.makefile("rb") as incoming:
            line.sendall(json.dumps(message, ensure_ascii=False).encode() + b"\n")
            found = _message(incoming.readline(largest))
            if patience := number(found.get("wait")):
                line.settimeout(min(patience, _LONGEST_WAIT))
                found = _message(incoming.readline(largest))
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
