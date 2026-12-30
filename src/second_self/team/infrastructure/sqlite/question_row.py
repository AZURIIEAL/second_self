"""A question as a row of the database, and back."""

import json
from typing import Final, TypeAlias

from second_self.team.domain.models.direction import Direction
from second_self.team.domain.models.ids import MemberId, QuestionId
from second_self.team.domain.models.question import Question
from second_self.team.domain.models.question_state import QuestionState

Row: TypeAlias = tuple[
    str, float, str, str, str, str, str, str, str, str, str, str, str, str, float, int, int, str | None, int, str, int
]
COLUMNS: Final = (
    "id, at, direction, member, person, project, text, branch, theirs, state, doing, looked, answer, why, seconds,"
    " tokens, held, thread, by_hand, correction, news"
)


def row_of(question: Question) -> Row:
    q = question
    return (
        q.id, q.at, q.direction.value, q.member, q.person, q.project, q.text, q.branch, q.theirs, q.state.value, q.doing,
        json.dumps(q.looked, ensure_ascii=False), q.answer, q.why, q.seconds, q.tokens, q.held, q.thread, q.by_hand,
        q.correction, q.news,
    )  # fmt: skip


def question_of(row: Row) -> Question:
    id, at, direction, member, person, project, text, branch, theirs, state, doing, looked = row[:12]
    answer, why, seconds, tokens, held, thread, by_hand, correction, news = row[12:]
    seen: list[str] = json.loads(looked)
    return Question(
        id=QuestionId(id), at=at, direction=Direction(direction), member=MemberId(member), person=person, project=project,
        text=text, branch=branch, theirs=theirs, state=QuestionState(state), doing=doing, looked=tuple(seen), answer=answer,
        why=why, seconds=seconds, tokens=tokens, held=held, thread=thread, by_hand=bool(by_hand), correction=correction,
        news=bool(news),
    )  # fmt: skip
