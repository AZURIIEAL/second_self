import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from second_self.team.domain.models.direction import Direction
from second_self.team.domain.models.happening import Happening
from second_self.team.domain.models.happening_kind import HappeningKind
from second_self.team.domain.models.ids import MemberId, QuestionId
from second_self.team.domain.models.log_part import LogPart
from second_self.team.domain.models.log_search import LogSearch
from second_self.team.domain.models.question import Question
from second_self.team.domain.models.question_state import QuestionState
from second_self.team.infrastructure.sqlite.log import SqliteLog
from second_self.work.infrastructure.sqlite.database import connect


def question(n: int, state: QuestionState = QuestionState.ANSWERED, direction: Direction = Direction.IN, person: str = "Sam") -> Question:
    return Question(
        id=QuestionId(f"q{n}"), at=float(n), direction=direction, member=MemberId(person), person=person, project="d:/app", text=f"Question {n}",
        branch="main", theirs=f"t{n}", state=state, doing="Reading", looked=("a.py", "ü.py"), answer="100% _sure_", why="busy", seconds=1.5, tokens=7,
        held=1, thread="t1", by_hand=True, correction="No", news=True,
    )  # fmt: skip


class SqliteLogTest(unittest.TestCase):
    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.file = Path(folder.name, "memory.db")
        database = connect(self.file)
        self.addCleanup(database.close)
        self.log = SqliteLog(database)

    def lines(self, part: LogPart = LogPart.ALL, person: str = "", words: str = "", before: float | None = None, limit: int = 50) -> list[str]:
        found = self.log.lines(LogSearch(part, person, words, before, limit))
        return [entry.kind.value if isinstance(entry, Happening) else entry.id for entry in found]

    def test_a_question_comes_back_as_it_was_also_after_a_restart(self) -> None:
        kept = question(1)
        self.log.keep(kept)
        with closing(connect(self.file)) as again:
            self.assertEqual(SqliteLog(again).find(kept.id), kept)
        self.assertEqual(self.log.find_from(MemberId("Sam"), "t1"), kept)
        self.assertIsNone(self.log.find_from(MemberId("Mira"), "t1"))
        self.assertIsNone(self.log.find(QuestionId("gone")))

    def test_the_latest_comes_first_in_pages(self) -> None:
        for n in range(1, 8, 2):
            self.log.keep(question(n))
        self.log.note(Happening(4.0, HappeningKind.LOCKED, project="d:/cv"))
        self.assertEqual(self.lines(), ["q7", "q5", "locked", "q3", "q1"])
        self.assertEqual(self.lines(limit=2), ["q7", "q5"])
        self.assertEqual(self.lines(limit=2, before=5.0), ["locked", "q3"])

    def test_parts_people_and_words(self) -> None:
        self.log.keep(question(1))
        self.log.keep(question(2, QuestionState.UNSURE, person="Mira"))
        self.log.keep(question(3, QuestionState.PREPARED))
        self.log.keep(question(4, QuestionState.WAITING, Direction.OUT))
        self.log.note(Happening(5.0, HappeningKind.JOINED, "Mira"))
        self.assertEqual(self.lines(LogPart.IN), ["q3", "q2", "q1"])
        self.assertEqual(self.lines(LogPart.OUT), ["q4"])
        self.assertEqual(self.lines(LogPart.NEEDS), ["q3", "q2"])
        self.assertEqual(self.lines(person="Mira"), ["joined", "q2"])
        self.assertEqual(self.lines(words="QUESTION 3"), ["q3"])
        self.assertEqual(self.lines(words="mira"), ["joined", "q2"])
        self.assertEqual(self.lines(words="100% _sure_", limit=1), ["q4"])
        for words in ("100_", "'; DROP TABLE questions; --", "\\"):
            self.assertEqual(self.lines(words=words), [])
        self.assertEqual(len(self.lines()), 5)

    def test_what_is_unfinished_and_what_is_news(self) -> None:
        self.log.keep(question(1))
        self.log.keep(question(2, QuestionState.WORKING))
        self.log.keep(question(3, QuestionState.UNSURE))
        self.assertEqual([q.id for q in self.log.unfinished()], ["q3", "q2"])
        self.assertEqual(len(self.log.news()), 3)

    def test_what_was_finished_meanwhile_is_not_given_up(self) -> None:
        self.log.keep(question(1, QuestionState.WORKING))
        lost, done = question(1, QuestionState.WORKING), question(1)
        lost.fail("Closed.")
        self.log.keep(done)
        self.log.give_up(lost)
        self.assertEqual(self.log.find(QuestionId("q1")), done)
        self.log.keep(question(2, QuestionState.WORKING))
        lost = question(2)
        lost.fail("Closed.")
        self.log.give_up(lost)
        found = self.log.find(QuestionId("q2"))
        assert found
        self.assertEqual((found.state, found.why, found.doing), (QuestionState.FAILED, "Closed.", ""))

    def test_counting(self) -> None:
        for n, state in enumerate((QuestionState.ANSWERED, QuestionState.REFUSED, QuestionState.STOPPED, QuestionState.WORKING), 1):
            self.log.keep(question(n, state))
        self.log.keep(question(9, direction=Direction.OUT))
        self.assertEqual(self.log.answered_since(MemberId("Sam"), 0.0), 3)
        self.assertEqual(self.log.answered_since(MemberId("Sam"), 1.0), 2)
        self.assertEqual(self.log.asked(), {"Sam": 4})
