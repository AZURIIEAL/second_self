"""Turn domain models into the plain values that leave the application."""

from typing import Final

from second_self.team.application.dto.acquaintance import Acquaintance
from second_self.team.application.dto.hello import Hello
from second_self.team.application.dto.log_line import LogLine
from second_self.team.application.dto.person import Person
from second_self.team.application.dto.post_item import PostItem
from second_self.team.application.dto.told import Told
from second_self.team.domain.models.greeting import Greeting
from second_self.team.domain.models.happening import Happening
from second_self.team.domain.models.introduction import Introduction
from second_self.team.domain.models.letter import Letter
from second_self.team.domain.models.member import Member
from second_self.team.domain.models.question import Question
from second_self.team.domain.models.question_state import QuestionState
from second_self.team.domain.models.visit import Visit

REMEMBERED: Final = "Memory: "  # what follows is what a piece of work is called here
_FROM_MEMORY: Final = "what their agent remembers about this project"


def line_of(entry: Question | Happening) -> LogLine:
    if isinstance(entry, Happening):
        return LogLine(
            id="", at=entry.at, kind=entry.kind.value, person=entry.person, project=entry.project, detail=entry.detail
        )
    return LogLine(
        id=entry.id,
        at=entry.at,
        kind="question",
        direction=entry.direction.value,
        person=entry.person,
        project=entry.project,
        branch=entry.branch,
        question=entry.text,
        state=entry.state.value,
        doing=entry.doing,
        looked=entry.looked,
        answer=entry.answer,
        why=entry.why,
        seconds=entry.seconds,
        tokens=entry.tokens,
        held=entry.held,
        thread=entry.thread,
        by_hand=entry.by_hand,
        correction=entry.correction,
    )


def visit_line(visit: Visit, now: float) -> LogLine:
    state = "working" if visit.is_there(now) else ""
    return LogLine(id=visit.id, at=visit.at, kind="looked", person=visit.person, looked=visit.chats, state=state)


def told_about(question: Question) -> Told:
    """What the other side may know. What went wrong here, and what work is called here, stays here."""
    match question.state:
        case QuestionState.ANSWERED | QuestionState.REFUSED:
            return Told(question.state.value, question.answer, looked_outside(question))
        case QuestionState.UNSURE:
            return Told(QuestionState.WAITING.value, question.answer, looked_outside(question))
        case QuestionState.PREPARED:
            return Told(QuestionState.WAITING.value, "")
        case state:
            return Told(state.value, "")


def looked_outside(question: Question) -> tuple[str, ...]:
    plain = tuple(what for what in question.looked if not what.startswith(REMEMBERED))
    return plain if len(plain) == len(question.looked) else (_FROM_MEMORY, *plain)


def person_of(member: Member, now: float, asked: int, visit: Visit | None = None) -> Person:
    """`visit` is the last time they looked at the work of the developer."""
    looking = ("chat" if visit.reading else "map") if visit and visit.is_there(now) else ""
    return Person(
        id=member.id,
        name=member.name,
        computer=member.computer,
        online=member.is_online(now),
        seen_at=member.seen_at,
        let_in=member.let_in,
        invited_by=member.invited_by,
        projects=member.projects,
        rule=member.rule.value,
        asked=asked,
        looking=looking,
    )


def hello_of(greeting: Greeting) -> Hello:
    return Hello(greeting.name, greeting.computer, greeting.port, greeting.projects, greeting.rule.value)


def acquaintance_of(introduction: Introduction) -> Acquaintance:
    return Acquaintance(
        pair=introduction.pair,
        key=introduction.key.hex(),
        name=introduction.name,
        computer=introduction.computer,
        address=introduction.address,
        port=introduction.port,
    )


def post_item_of(letter: Letter) -> PostItem:
    about = letter.about
    if isinstance(about, Introduction):
        return PostItem(id=letter.id, acquaintance=acquaintance_of(about))
    return PostItem(
        id=letter.id,
        question=about.question,
        state=about.state.value,
        text=about.text,
        looked=about.looked,
        correction=about.correction,
    )
