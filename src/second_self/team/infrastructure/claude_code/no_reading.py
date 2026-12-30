from collections.abc import Iterator

from second_self.team.domain.models.step import Step
from second_self.team.domain.ports.reading import Reading


class NoReading(Reading):
    """An answer that cannot even be begun."""

    def __init__(self, problem: str) -> None:
        self._problem = problem

    def steps(self) -> Iterator[Step]:
        return iter(())

    def answer(self) -> None:
        return None

    @property
    def problem(self) -> str:
        return self._problem

    def stop(self) -> None:
        return None
