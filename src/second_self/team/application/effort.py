from threading import Lock

from second_self.team.domain.models.ids import MemberId
from second_self.team.domain.ports.reading import Reading


class Effort:
    """One answer that is being worked out. It can be stopped before the agent has even begun."""

    def __init__(self, member: MemberId, project: str) -> None:
        self.member = member
        self.project = project
        self._lock = Lock()
        self._reading: Reading | None = None
        self._stopped = False

    @property
    def is_stopped(self) -> bool:
        return self._stopped

    def attach(self, reading: Reading) -> None:
        with self._lock:
            self._reading = reading
            stopped = self._stopped
        if stopped:
            reading.stop()

    def stop(self) -> None:
        with self._lock:
            self._stopped = True
            reading = self._reading
        if reading:
            reading.stop()
