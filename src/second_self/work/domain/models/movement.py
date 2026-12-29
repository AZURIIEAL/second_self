from dataclasses import dataclass

from second_self.work.domain.models.thread import Thread


@dataclass(frozen=True, slots=True)
class Movement:
    """What your attention has been doing over the last working day."""

    current: Thread
    juggling: tuple[Thread, ...]  # threads you keep switching between
    detour_from: Thread | None  # the main work, if this looks like a short side trip
    drifting: tuple[Thread, ...]  # was close a working day ago, and is slipping away
