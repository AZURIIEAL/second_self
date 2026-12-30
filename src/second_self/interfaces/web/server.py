"""Serve the page to a browser on this machine, and to nobody else."""

import json
import sys
import traceback
from collections.abc import Callable, Mapping
from contextlib import AbstractContextManager, nullcontext
from dataclasses import asdict, is_dataclass
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from importlib.resources import files
from threading import Lock
from typing import Final, TypeAlias
from urllib.parse import parse_qsl, urlsplit

from second_self.character.application.errors import CharacterError
from second_self.conversation.application.errors import ConversationError
from second_self.interfaces.arguments import WrongValue
from second_self.interfaces.web.api import Api
from second_self.interfaces.web.chat_api import ChatApi
from second_self.interfaces.web.given import Given
from second_self.interfaces.web.guard import HEADERS, KEY, is_allowed
from second_self.interfaces.web.key import fits
from second_self.interfaces.web.team_api import TeamApi
from second_self.team.application.errors import TeamError
from second_self.work.application.errors import WorkError

_ADDRESS: Final = "127.0.0.1"
_LARGEST: Final = 2_000_000  # bytes in one change: a long log can be pasted into a chat
_KINDS: Final = {
    ".html": "text/html; charset=utf-8",
    ".js": "text/javascript; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".svg": "image/svg+xml",
    ".woff2": "font/woff2",
}
_Actions: TypeAlias = Mapping[str, Callable[[Given], object]]
_PAGE: Final = files("second_self.interfaces.web") / "static"


class WebServer(ThreadingHTTPServer):
    daemon_threads = True
    request_queue_size = 128  # one page asks for more files at once than the usual 5
    # On Windows this would let two programs answer at the same address.
    allow_reuse_address = sys.platform != "win32"

    def __init__(self, api: Api, chats: ChatApi, team: TeamApi, port: int, key: str) -> None:
        super().__init__((_ADDRESS, port), _Visit)
        self.api = api
        # These see to it themselves that nobody gets in the way of anybody.
        self.free_questions: _Actions = {**chats.questions, **team.questions}
        self.free_changes: _Actions = {**chats.changes, **team.changes}
        self.key = key
        self.one_at_a_time = Lock()  # a browser asks for several things at once, but there is one memory

    def handle_error(self, request: object, client_address: object) -> None:
        """Closing the page in the middle of an answer is not a problem worth reporting."""
        if not isinstance(sys.exception(), ConnectionError):
            traceback.print_exc(file=sys.stderr)

    @property
    def url(self) -> str:
        return page_address(self.server_port, self.key)


def page_address(port: int, key: str) -> str:
    # What follows the '#' stays in the browser: it is not sent, and not written down anywhere on the way.
    return f"http://{_ADDRESS}:{port}/#key={key}"


class _Visit(BaseHTTPRequestHandler):
    server: WebServer
    protocol_version = "HTTP/1.1"  # one connection serves many requests
    timeout = 60  # seconds before an unused connection is closed

    def do_GET(self) -> None:
        asked = urlsplit(self.path)
        if not is_allowed("GET", dict(self.headers), self.server.server_port):
            self._send_json(HTTPStatus.FORBIDDEN, {"error": "Open this page on the computer it runs on."})
        elif asked.path.startswith("/api/"):
            of_memory, free = self.server.api.questions, self.server.free_questions
            self._answer(of_memory, free, asked.path, dict(parse_qsl(asked.query)))
        else:
            self._send_file(asked.path.lstrip("/") or "index.html")

    def do_POST(self) -> None:
        length = int(self.headers.get("Content-Length") or 0)
        if not is_allowed("POST", dict(self.headers), self.server.server_port) or length > _LARGEST:
            self.close_connection = True
            self._send_json(HTTPStatus.FORBIDDEN, {"error": "Only the page itself can change things."})
            return
        try:
            given: object = json.loads(self.rfile.read(length))
        except ValueError:
            given = None
        if isinstance(given, dict):
            self._answer(self.server.api.changes, self.server.free_changes, self.path, given)
        else:
            self._send_json(HTTPStatus.BAD_REQUEST, {"error": "That could not be read."})

    def log_message(self, format: str, *args: object) -> None:
        """Say nothing: a line for every request would only bury real problems."""

    def _answer(self, of_memory: _Actions, free: _Actions, path: str, given: Given) -> None:
        if not fits(self.headers.get(KEY, ""), self.server.key):
            self._send_json(HTTPStatus.UNAUTHORIZED, {"error": "Open this page with: second-self ui"})
            return
        name = path.removeprefix("/api/")
        action = free.get(name) or of_memory.get(name)
        if action is None:
            self._send_json(HTTPStatus.NOT_FOUND, {"error": "There is nothing here."})
            return
        turn: AbstractContextManager[object] = nullcontext() if name in free else self.server.one_at_a_time
        try:
            with turn:
                found = action(given)
        except (WrongValue, WorkError, CharacterError, ConversationError, TeamError) as error:
            self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(error)})
        except Exception as error:  # one bad answer must not take the page down
            traceback.print_exc(file=sys.stderr)
            self._send_json(HTTPStatus.INTERNAL_SERVER_ERROR, {"error": f"That failed: {type(error).__name__}"})
        else:
            self._send_json(HTTPStatus.OK, found)

    def _send_file(self, name: str) -> None:
        # Only names that are in the folder are served, so no path can lead out of it.
        file = next((file for file in _PAGE.iterdir() if file.name == name), None)
        kind = _KINDS.get(name[name.rfind(".") :]) if file else None
        if file and kind:
            self._send(HTTPStatus.OK, kind, file.read_bytes())
        else:
            self._send_json(HTTPStatus.NOT_FOUND, {"error": "There is nothing here."})

    def _send_json(self, status: HTTPStatus, found: object) -> None:
        self._send(status, "application/json", json.dumps(found, default=_plain, ensure_ascii=False).encode())

    def _send(self, status: HTTPStatus, kind: str, body: bytes) -> None:
        self.send_response(status)
        for name, value in {**HEADERS, "Content-Type": kind, "Content-Length": str(len(body))}.items():
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(body)


def _plain(value: object) -> object:
    if is_dataclass(value) and not isinstance(value, type):
        return asdict(value)
    raise TypeError(f"{type(value).__name__} cannot leave the application")
