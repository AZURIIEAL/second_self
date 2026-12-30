from collections.abc import Callable
from typing import Final

from second_self.team.application.under_way import UnderWay
from second_self.team.domain.models.direction import Direction
from second_self.team.domain.ports.log import Log
from second_self.team.domain.ports.scratch import Scratch

_LOST: Final = 1200.0  # seconds: no answer takes this long


class TidyUp:
    """A program can end in the middle of an answer. The log should not say for ever that it is being worked on."""

    def __init__(self, log: Log, under_way: UnderWay, scratch: Scratch, clock: Callable[[], float]) -> None:
        self._log = log
        self._under_way = under_way
        self._scratch = scratch
        self._clock = clock

    def execute(self) -> None:
        """Only for the program that answers: it alone knows what is really being worked on."""
        self._scratch.sweep()
        for question in self._log.unfinished():
            if not question.is_open:
                continue
            if question.direction is Direction.IN and not self._under_way.has(question.id):
                question.fail("Second Self was closed before the answer was there.")
                self._log.give_up(question)
            elif question.direction is Direction.OUT and self._clock() - question.at > _LOST:
                question.fail("The agent that asked was closed before the answer was there.")
                self._log.give_up(question)
