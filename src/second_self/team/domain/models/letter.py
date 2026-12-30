from dataclasses import dataclass

from second_self.team.domain.models.ids import LetterId, MemberId, QuestionId
from second_self.team.domain.models.introduction import Introduction
from second_self.team.domain.models.late_answer import LateAnswer


@dataclass(frozen=True, slots=True)
class Letter:
    """Something for a member that waits until they are in touch."""

    id: LetterId
    to: MemberId
    about: LateAnswer | Introduction
    question: QuestionId | None = None  # here, when it is about one
