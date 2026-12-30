from collections.abc import Callable
from threading import Lock
from typing import Final

from second_self.team.application.effort import Effort
from second_self.team.domain.models.ids import MemberId, QuestionId

_AT_ONCE: Final = 2  # each is a program that uses the developer's plan


class UnderWay:
    """The answers that are being worked out at this moment, by whichever thread. They end with the program."""

    def __init__(self) -> None:
        self._efforts: dict[QuestionId, Effort] = {}
        self._lock = Lock()

    def begin(self, id: QuestionId, member: MemberId, project: str) -> Effort | None:
        """Nothing when there is enough going on already."""
        with self._lock:
            if len(self._efforts) >= _AT_ONCE:
                return None
            self._efforts[id] = Effort(member, project)
            return self._efforts[id]

    def end(self, id: QuestionId) -> None:
        with self._lock:
            self._efforts.pop(id, None)

    def has(self, id: QuestionId) -> bool:
        with self._lock:
            return id in self._efforts

    def stop(self, id: QuestionId) -> bool:
        return self._stop(lambda other, effort: other == id)

    def stop_about(self, project: str) -> bool:
        return self._stop(lambda id, effort: effort.project == project)

    def stop_for(self, member: MemberId) -> bool:
        return self._stop(lambda id, effort: effort.member == member)

    def stop_all(self) -> bool:
        return self._stop(lambda id, effort: True)

    def _stop(self, is_meant: Callable[[QuestionId, Effort], bool]) -> bool:
        with self._lock:
            meant = [effort for id, effort in self._efforts.items() if is_meant(id, effort)]
        for effort in meant:  # stopping waits for a program, so nobody else may have to wait for that
            effort.stop()
        return bool(meant)
