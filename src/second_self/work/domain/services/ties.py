"""Find which pieces of work belong together, because they used the same files.

A file that nearly everything touches, such as a README, says little about two pieces of
work. A file that only those two ever used says a lot.
"""

import math
from collections import defaultdict
from collections.abc import Iterable
from itertools import combinations
from typing import Final

from second_self.work.domain.models.ids import ThreadId
from second_self.work.domain.models.thread import Thread
from second_self.work.domain.models.tie import Tie
from second_self.work.domain.services.paths import is_complete

_STRONGEST: Final = 3  # for each piece of work: with every tie there is, nobody could follow a single one


def users_of_files(threads: Iterable[Thread]) -> dict[str, dict[ThreadId, float]]:
    """Which work used each file, and how much it had to do with it."""
    users: dict[str, dict[ThreadId, float]] = defaultdict(dict)
    for thread in threads:
        for path, involvement in thread.used_files.items():
            # A name without its folder could be a file of any project.
            if is_complete(path):
                users[path][thread.id] = involvement
    return dict(users)


def tie_together(users: dict[str, dict[ThreadId, float]]) -> list[Tie]:
    """The strongest ties of each piece of work."""
    everybody = {thread for together in users.values() for thread in together}
    shared: dict[tuple[ThreadId, ThreadId], dict[str, float]] = defaultdict(dict)
    for path, together in users.items():
        telling = math.log((1 + len(everybody)) / len(together))
        for one, other in combinations(sorted(together), 2):
            shared[one, other][path] = telling * min(together[one], together[other])
    ties = [_tie(one, other, files) for (one, other), files in shared.items()]
    ties.sort(key=lambda tie: (-tie.strength, tie.one, tie.other))
    count: dict[ThreadId, int] = defaultdict(int)
    kept: list[Tie] = []
    for tie in ties:
        # One that is strong for either of the two stays, so nothing loses its best tie.
        if min(count[tie.one], count[tie.other]) < _STRONGEST:
            kept.append(tie)
        count[tie.one] += 1
        count[tie.other] += 1
    return kept


def _tie(one: ThreadId, other: ThreadId, files: dict[str, float]) -> Tie:
    telling_first = sorted(files, key=lambda path: (-files[path], path))
    return Tie(one, other, sum(files.values()), tuple(telling_first))
