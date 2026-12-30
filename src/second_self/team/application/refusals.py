"""What somebody hears who gets no answer. A locked project sounds just like one that does not exist."""

from collections.abc import Sequence
from typing import Final

from second_self.team.domain.models.group import Group
from second_self.team.domain.models.refusal import Refusal

_NAMED: Final = 30


def told(why: Refusal, group: Group, project: str, open_ones: Sequence[str]) -> str:
    match why:
        case Refusal.LOCKED | Refusal.UNKNOWN:
            there = f"Open are: {', '.join(open_ones[:_NAMED])}." if open_ones else "No project is open right now."
            return f'There is no open project called "{project}" here. {there}'
        case Refusal.NO_BRANCH:
            return f"There is no branch with this name in {project}."
        case Refusal.NOBODY:
            return f"{group.me} lets nobody be answered right now."
        case Refusal.LIMIT:
            return f"That was {group.a_day} questions in one day, which is as many as {group.me} allows. Try again later."
        case Refusal.BUSY:
            return f"The agent of {group.me} is busy with other questions. Try again in a minute."
        case Refusal.NOT_LET_IN:
            return f"{group.me} has not said yes to you being in the group yet."
        case Refusal.DECLINED:
            return f"{group.me} looked at this question, and does not want to answer it."
