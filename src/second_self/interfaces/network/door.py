"""The door for the others in the group. It knows a few things, and all of them need a key.

It is not the page: that one answers only this computer. Here a line is encrypted before the first
word is said. Others can ask and look, and change nothing. What they may see is not decided here.
"""

import json
import ssl
import sys
import traceback
from collections.abc import Callable, Mapping
from contextlib import AbstractContextManager, suppress
from dataclasses import asdict
from ipaddress import IPv4Address
from socket import socket
from socketserver import BaseRequestHandler, ThreadingTCPServer
from threading import BoundedSemaphore
from typing import Final, TypeAlias

from second_self.interfaces.arguments import WrongValue, optional_text, required_text
from second_self.team.application.dto.asked import Asked
from second_self.team.application.dto.hello import Hello
from second_self.team.application.errors import TeamError
from second_self.team.application.team_actions import TeamActions
from second_self.team.application.use_cases.find_key import INVITED

OpenTeam: TypeAlias = Callable[[], AbstractContextManager[TeamActions]]
Secure: TypeAlias = Callable[[socket, Callable[[str], bytes | None]], tuple[ssl.SSLSocket, str]]

_PATIENCE: Final = 5.0  # seconds
_AT_ONCE: Final = 24  # visitors
_LARGEST: Final = 100_000  # bytes of one message


class Door(ThreadingTCPServer):
    daemon_threads = True
    request_queue_size = 32
    # On Windows this would let two programs answer at the same address.
    allow_reuse_address = sys.platform != "win32"

    def __init__(self, address: str, port: int, secure: Secure, team: OpenTeam) -> None:
        super().__init__((address, port), _Visitor)
        self.secure = secure
        self.team = team
        self.room = BoundedSemaphore(_AT_ONCE)

    def verify_request(self, request: object, client_address: object) -> bool:
        """Only from this network. A router that lets the internet in does not change that."""
        host = client_address[0] if isinstance(client_address, tuple) else ""
        return not IPv4Address(host).is_global

    def handle_error(self, request: object, client_address: object) -> None:
        if not isinstance(sys.exception(), OSError):  # a line that breaks is not worth reporting
            traceback.print_exc(file=sys.stderr)


class _Visitor(BaseRequestHandler):
    server: Door
    request: socket

    def handle(self) -> None:
        if not self.server.room.acquire(blocking=False):
            return
        try:
            self.request.settimeout(_PATIENCE)
            with suppress(OSError):  # they have no key, or are gone
                line, who = self.server.secure(self.request, self._key_of)
                with line:
                    self._serve(line, who)
        finally:
            self.server.room.release()

    def _key_of(self, who: str) -> bytes | None:
        with self.server.team() as team:
            return team.find_key.execute(who)

    def _serve(self, line: ssl.SSLSocket, who: str) -> None:
        with line.makefile("rb") as incoming:
            message = _message(incoming.readline(_LARGEST))
        with self.server.team() as team:
            if message.get("what") == "ask" and who != INVITED:
                self._answer(line, who, message, team)
                return
            try:
                found = self._carry_out(who, message, team)
            except (TeamError, WrongValue) as error:
                found = {"error": str(error)}
            except Exception:
                traceback.print_exc(file=sys.stderr)
                found = {"error": "It failed there."}
            _send(line, found)

    def _carry_out(self, who: str, message: Mapping[str, object], team: TeamActions) -> Mapping[str, object]:
        """Somebody who only has a code can join, and nothing else. Whoever is in the group cannot join again."""
        address = str(self.client_address[0])
        match message.get("what"):
            case "join" if who == INVITED:
                return asdict(team.welcome.execute(_hello(message), address))
            case "greet" if who != INVITED:
                return asdict(team.greeting.execute(who, _hello(message), address))
            case "received" if who != INVITED:
                team.greeting.handed_over(who, _texts(message, "letters"))
                return {}
            case "look" if who != INVITED:
                reading = message.get("reading") is True
                return asdict(team.show.look(who, optional_text(message, "known") or "", reading))
            case "chat" if who != INVITED:
                return asdict(team.show.chat(who, required_text(message, "work")))
            case "search" if who != INVITED:
                return asdict(team.show.search(who, required_text(message, "words")))
            case "part" if who != INVITED:
                team.greeting.goodbye(who)
                return {}
            case _:
                raise WrongValue("That is not something to ask here.")

    def _answer(self, line: ssl.SSLSocket, who: str, message: Mapping[str, object], team: TeamActions) -> None:
        try:
            asked = _asked(message)
            _send(line, {"wait": team.answer.patience()})
            found: Mapping[str, object] = asdict(team.answer.execute(who, asked))
        except (TeamError, WrongValue) as error:
            _send(line, {"error": str(error)})
            return
        except OSError:
            raise
        except Exception:
            traceback.print_exc(file=sys.stderr)
            _send(line, {"state": "failed", "text": ""})
            return
        try:
            _send(line, found)
        except OSError:
            team.decide.deliver_later(who, asked.id)


def _send(line: ssl.SSLSocket, message: Mapping[str, object]) -> None:
    line.sendall(json.dumps(message, ensure_ascii=False).encode() + b"\n")


def _message(line: bytes) -> Mapping[str, object]:
    try:
        found: object = json.loads(line)
    except ValueError:
        return {}
    return found if isinstance(found, dict) else {}


def _part(message: Mapping[str, object], name: str) -> Mapping[str, object]:
    found = message.get(name)
    if not isinstance(found, dict):
        raise WrongValue(f"'{name}' is needed.")
    return found


def _hello(message: Mapping[str, object]) -> Hello:
    given = _part(message, "hello")
    port = given.get("port")
    if not isinstance(port, int) or not 0 < port < 65536:
        raise WrongValue("'port' has to be a port.")
    return Hello(
        optional_text(given, "name") or "", optional_text(given, "computer") or "", port, _texts(given, "projects"),
        optional_text(given, "rule") or "",
    )  # fmt: skip


def _asked(message: Mapping[str, object]) -> Asked:
    given = _part(message, "asked")
    return Asked(
        required_text(given, "id"), required_text(given, "project"), required_text(given, "question"),
        optional_text(given, "branch") or "",
    )  # fmt: skip


def _texts(given: Mapping[str, object], name: str) -> tuple[str, ...]:
    found = given.get(name)
    if not isinstance(found, list):
        raise WrongValue(f"'{name}' has to be a list.")
    return tuple(item for item in found if isinstance(item, str))
