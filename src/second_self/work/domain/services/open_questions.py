"""Find the questions an agent asked last and never got an answer to."""

import re
from collections.abc import Iterable, Mapping, Set
from typing import Final

from second_self.work.domain.models.ids import SessionId, TurnId
from second_self.work.domain.models.thread import Thread
from second_self.work.domain.models.turn import Turn
from second_self.work.domain.models.working_tree import WorkingTree

_SAVING: Final = re.compile(r"\bcommit\b", re.IGNORECASE)


def open_questions(
    threads: Iterable[Thread], trees: Mapping[str, WorkingTree], open_sessions: Set[SessionId], settled: Set[TurnId]
) -> list[tuple[Turn, Thread]]:
    """`open_sessions` are still going on, so their questions are not left behind."""
    last_in_session: dict[SessionId, Turn] = {}
    last_in_work: dict[TurnId, Thread] = {}
    for thread in threads:
        last_in_work[thread.turns[-1].id] = thread
        for turn in thread.turns:
            if turn.session not in last_in_session or last_in_session[turn.session].at < turn.at:
                last_in_session[turn.session] = turn
    return [
        (turn, last_in_work[turn.id])
        for session, turn in last_in_session.items()
        # Work that went on in another session got its answer there.
        if turn.id in last_in_work
        and turn.questions
        and session not in open_sessions
        and turn.id not in settled
        and not _was_only_about_saving(turn, trees.get(turn.project))
    ]


def _was_only_about_saving(turn: Turn, tree: WorkingTree | None) -> bool:
    """"Shall I commit this?" needs no answer once nothing is left to commit."""
    return tree is not None and tree.is_clean and all(_SAVING.search(question) for question in turn.questions)
