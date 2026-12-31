import tempfile
import unittest
from pathlib import Path

from second_self.team.domain.models.happening import Happening
from second_self.team.domain.models.happening_kind import HappeningKind
from second_self.team.domain.models.ids import MemberId, VisitId
from second_self.team.domain.models.log_part import LogPart
from second_self.team.domain.models.log_search import LogSearch
from second_self.team.domain.models.visit import Visit
from second_self.team.infrastructure.sqlite.log import SqliteLog
from second_self.team.infrastructure.sqlite.visit_repository import SqliteVisitRepository
from second_self.work.infrastructure.sqlite.database import connect

SAM = MemberId("s")


def visit(n: int, *chats: str, person: str = "Sam") -> Visit:
    return Visit(id=VisitId(f"v{n}"), member=MemberId(person[0].lower()), person=person, at=float(n), seen_at=float(n), chats=chats)


class VisitsTest(unittest.TestCase):
    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        database = connect(Path(folder.name, "memory.db"))
        self.addCleanup(database.close)
        self.visits, self.log = SqliteVisitRepository(database), SqliteLog(database)

    def test_a_visit_comes_back_as_it_was(self) -> None:
        self.assertIsNone(self.visits.latest(SAM))
        kept = visit(1, "Zebra, in app", "Apple, in app")
        kept.reading = True
        self.visits.keep(kept)
        self.visits.keep(visit(3, person="Mira"))
        self.assertEqual(self.visits.latest(SAM), kept)

    def test_two_at_once_lose_nothing(self) -> None:
        self.visits.keep(visit(1))
        first, second = self.visits.latest(SAM), self.visits.latest(SAM)
        assert first and second
        first.open("One", 5.0)
        second.open("Two", 4.0)
        self.visits.keep(first)
        self.visits.keep(second)
        latest = self.visits.latest(SAM)
        assert latest
        self.assertEqual((latest.chats, latest.seen_at), (("One", "Two"), 5.0))

    def test_they_are_in_the_log(self) -> None:
        self.visits.keep(visit(1, "Login 100%, in app"))
        self.log.note(Happening(2.0, HappeningKind.LOCKED, project="d:/cv"))
        self.visits.keep(visit(3, person="Mira"))

        def found(part: LogPart = LogPart.ALL, person: str = "", words: str = "", before: float | None = None) -> list[float]:
            return [entry.at for entry in self.log.lines(LogSearch(part, person, words, before, 50))]

        self.assertEqual(found(), [3.0, 2.0, 1.0])
        self.assertEqual((found(person="Mira"), found(words="100%"), found(before=2.0)), ([3.0], [1.0], [1.0]))
        self.assertEqual(found(LogPart.IN), [])

    def test_when_a_visit_ends(self) -> None:
        one = visit(0)
        self.assertEqual([one.is_there(now) for now in (11.0, 13.0)], [True, False])
        self.assertEqual([one.goes_on(now) for now in (599.0, 601.0)], [True, False])
