from collections.abc import Iterator
from typing import Protocol

from second_self.team.domain.models.answer import Answer
from second_self.team.domain.models.step import Step


class Reading(Protocol):
    """An agent that is working out one answer."""

    def steps(self) -> Iterator[Step]:
        """What it does, as it happens. This ends when it is done, or was stopped."""
        ...

    def answer(self) -> Answer | None:
        """After the steps. Nothing when it was stopped or did not finish."""
        ...

    @property
    def problem(self) -> str:
        """Why there is no answer, when it was not stopped by the developer."""
        ...

    def stop(self) -> None:
        """Can be called at any time, by anybody, also twice."""
        ...
