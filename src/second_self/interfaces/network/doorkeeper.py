import sys
import traceback
from collections.abc import Callable
from threading import Event, Thread
from typing import Final

from second_self.interfaces.network.door import Door, OpenTeam

_EVERY: Final = 20.0  # seconds between two rounds


class Doorkeeper:
    """Opens the door while the developer is in a group, and keeps in touch with the others.

    Without a group there is no door at all: nothing listens, and nobody is called.
    """

    def __init__(self, team: OpenTeam, make_door: Callable[[int], Door], every: float = _EVERY) -> None:
        """`make_door` opens one at this port."""
        self._team = team
        self._make_door = make_door
        self._every = every
        self._door: Door | None = None
        self._serving: Thread | None = None
        self._nudged = Event()
        self._ended = False
        self._thread = Thread(target=self._run, daemon=True)
        self.problem = ""  # why nobody can come in, although somebody should

    def begin(self) -> None:
        self._thread.start()

    def nudge(self) -> None:
        """Something changed: look at once."""
        self._nudged.set()

    def end(self) -> None:
        self._ended = True
        self._nudged.set()
        self._thread.join(10)
        self._close()

    def look_after(self) -> None:
        """One round: is the door as it should be, and how is everybody?"""
        with self._team() as team:
            group = team.see.execute().group
            if group is None:
                self._close()
                self.problem = ""
                return
            self._open(group.port)
            if self._door:
                team.tidy_up.execute()
            team.keep_in_touch.execute()

    def _run(self) -> None:
        while not self._ended:
            self._nudged.clear()
            try:
                self.look_after()
            except Exception:  # the next round may go better
                traceback.print_exc(file=sys.stderr)
            self._nudged.wait(self._every)

    def _open(self, port: int) -> None:
        if self._door and self._door.server_address[1] == port:
            return
        self._close()
        try:
            self._door = self._make_door(port)
        except OSError:
            self.problem = f"Another program uses port {port}, so nobody can ask you anything."
            return
        self.problem = ""
        self._serving = Thread(target=self._door.serve_forever, kwargs={"poll_interval": 0.1}, daemon=True)
        self._serving.start()

    def _close(self) -> None:
        if self._door and self._serving:
            self._door.shutdown()
            self._door.server_close()
            self._serving.join()
        self._door = self._serving = None
