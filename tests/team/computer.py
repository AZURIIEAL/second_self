"""A whole Second Self with a memory of its own, that others can really call. It all stays inside this computer."""

import os
import tempfile
import unittest
from collections.abc import Iterator, Sequence
from contextlib import closing, contextmanager
from pathlib import Path
from threading import Thread
from unittest.mock import patch

from second_self.bootstrap import following, remembering, with_others
from second_self.interfaces.network.door import Door
from second_self.team.application.dto.log_line import LogLine
from second_self.team.application.dto.person import Person
from second_self.team.application.dto.team_view import TeamView
from second_self.team.application.team_actions import TeamActions
from second_self.team.application.under_way import UnderWay
from second_self.team.infrastructure.network.secure_line import receive
from second_self.work.domain.models.running_agent import RunningAgent
from second_self.work.domain.models.turn import Turn
from second_self.work.infrastructure.sqlite.database import connect
from second_self.work.infrastructure.sqlite.turn_repository import SqliteTurnRepository
from tests.team.fakes import FakeAnswerer
from tests.work.memory import FixedAgents

HERE = "127.0.0.1"


class Computer:
    def __init__(self, test: unittest.TestCase, turns: Sequence[Turn] = ()) -> None:
        folder = tempfile.TemporaryDirectory()
        test.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.agent = FakeAnswerer()
        self.under_way = UnderWay()
        self.running: list[RunningAgent] = []
        self.remember(turns)
        self.door = Door(HERE, 0, receive, self.team)
        self.port: int = self.door.server_address[1]
        serving = Thread(target=self.door.serve_forever, kwargs={"poll_interval": 0.01})
        serving.start()
        test.addCleanup(serving.join)
        test.addCleanup(self.door.server_close)
        test.addCleanup(self.door.shutdown)

    @contextmanager
    def team(self) -> Iterator[TeamActions]:
        with closing(connect(self.folder / "memory.db")) as database:
            with patch("second_self.bootstrap.ClaudeCodeAgents", return_value=FixedAgents(*self.running)):  # never the real ones
                work = following(database, self.folder / "no history")
            yield with_others(database, work, remembering(work), self.under_way, self.port, self.agent)

    def remember(self, turns: Sequence[Turn]) -> None:
        with closing(connect(self.folder / "memory.db")) as database:
            SqliteTurnRepository(database).save(turns)

    # What a test wants to know most often.

    def see(self) -> TeamView:
        with self.team() as team:
            return team.see.execute()

    def locked(self) -> list[str]:
        return [project.path for project in self.see().projects if project.locked]

    def log(self) -> list[LogLine]:
        with self.team() as team:
            return list(team.read_log.execute().lines)

    def questions(self) -> list[LogLine]:
        return [line for line in self.log() if line.kind == "question"]

    def happened(self) -> list[str]:
        return [line.kind for line in reversed(self.log()) if line.kind != "question"]

    def person(self, name: str) -> Person:
        return next(person for person in self.see().people if person.name == name)

    def ask(self, person: str, project: str = "app", question: str = "How does the login work?", branch: str = "") -> LogLine:
        with self.team() as team:
            return team.ask.execute(person, project, question, branch)

    def greet_everybody(self) -> None:
        with self.team() as team:
            team.keep_in_touch.execute()

    def share_chats(self, shared: bool = True) -> None:
        with self.team() as team:
            team.share_chats.execute(shared)

    def id_of(self, name: str) -> str:
        return self.person(name).id

    def lock(self, project: str, locked: bool = True) -> None:
        with self.team() as team:
            team.lock.execute(project, locked)


def on_this_computer(test: unittest.TestCase) -> None:
    """Nothing in a test may be reached from the network, or ask somebody on it."""
    environment = patch.dict(os.environ, {"SECOND_SELF_ADDRESS": HERE})
    environment.start()
    test.addCleanup(environment.stop)
    looking_up = patch("second_self.team.infrastructure.network.calling.find_computer", return_value=HERE)
    looking_up.start()
    test.addCleanup(looking_up.stop)


def start_group(host: Computer, name: str = "Abe") -> None:
    with host.team() as team:
        team.start.execute("Studio Two", name)


def join(host: Computer, guest: Computer, name: str) -> None:
    with host.team() as team:
        team.invite.execute()
    invitation = host.see().invitation
    assert invitation
    with guest.team() as team:
        team.join.execute(invitation.code, name)
