"""How much each clue adds when a new message is held against every piece of work.

The tracker only says which piece of work won, so the sum is written out again here. When the
two disagree about the winner, the diagram is wrong and is not drawn.
"""

from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Final

from docs.invented.history import AFTER_A_BREAK, BLOG, DARK, SHOP, WEDNESDAY, history, turn
from second_self.work.domain.models.thread import Thread
from second_self.work.domain.models.turn import Turn
from second_self.work.domain.models.weights import Weights
from second_self.work.domain.models.wording import Wording
from second_self.work.domain.services.tracker import track
from second_self.work.domain.services.vocabulary import Vocabulary
from second_self.work.domain.services.word_pieces import wording_of

NEW: Final = "New work"
_WEIGHTS: Final = Weights()
_LONG_BREAK: Final = 6 * 3600
_LONG_MESSAGE: Final = 15
_EVENING: Final = 3 * 3600  # seconds after noon


@dataclass(frozen=True, slots=True)
class Clues:
    """For one piece of work: the moment, the files, the words of the developer, and those of the agent."""

    work: str
    moment: float
    files: float
    said: float
    reply: float

    @property
    def score(self) -> float:
        return self.moment + self.files + self.said + self.reply


@dataclass(frozen=True, slots=True)
class Weighed:
    said: str
    bar: float  # what a piece of work needs to win
    clues: tuple[Clues, ...]
    winner: str


def examples() -> list[Weighed]:
    before = history(WEDNESDAY)
    last = before[-1]
    evening = last.at + _EVENING
    shop, blog = SHOP + "/src/", BLOG + "/"
    return [
        weigh(before, history(AFTER_A_BREAK)[len(before)]),
        weigh(before, turn("push", last.session, last.at + 60, BLOG, "ok push it", "Pushed.")),
        weigh(before, turn("mail", "evening", evening, SHOP, "send a newsletter every friday with the new products of that week",
                           "The newsletter goes out every friday at nine.", (shop + "newsletter.py", shop + "mail.py"))),
        weigh(before, turn("dark", "evening", evening, BLOG, "teh drak mode swich does nothing on old phones",
                           "Old phones do not know the new colour function. The switch works there now.", (blog + "switch.js",))),
    ]  # fmt: skip


def weigh(before: Sequence[Turn], new: Turn) -> Weighed:
    tracker = track(before)
    vocabulary = Vocabulary()
    for told in (*before, new):
        vocabulary.learn(wording_of(told))
    raw = wording_of(new)
    wording = Wording(vocabulary.weigh(raw.said), vocabulary.weigh(raw.reply))
    earlier = [told for told in before if told.session == new.session]
    last = tracker.placed[earlier[-1].id] if earlier else None
    seen = {tracker.placed[told.id] for told in earlier}
    rest = min(1.0, (new.at - earlier[-1].at) / _LONG_BREAK) if earlier else 0.0
    substance = min(1.0, len(new.text.split()) / _LONG_MESSAGE)
    threads = list(tracker.threads.values())

    clues = []
    for thread in threads:
        moment = _WEIGHTS.fresh / (1 + (tracker.tick + 1 - thread.last_tick) / 5)
        if thread.id == last:
            moment += _WEIGHTS.same_session * (1 - _WEIGHTS.pause * rest)
        elif thread.id in seen:
            moment += _WEIGHTS.seen_in_session
        clues.append(
            Clues(
                work=thread.own_name,
                moment=moment,
                files=_WEIGHTS.files * _shared_files(new, thread, threads),
                said=_WEIGHTS.words * substance**0.5 * thread.topic.resembles(wording.said),
                reply=_WEIGHTS.reply * thread.topic.resembles(wording.reply),
            )
        )
    bar = _WEIGHTS.new + _WEIGHTS.substance * substance
    bar = bar * (1 - _WEIGHTS.brevity * (1 - substance)) if last else bar + _WEIGHTS.new_session
    can_win = [clue for clue, thread in zip(clues, threads) if thread.project == new.project or (thread.id == last and not new.files)]
    best = max(can_win, key=lambda clue: clue.score)
    winner = best.work if best.score > bar else NEW
    chosen = tracker.place(new)
    if winner != (NEW if len(chosen.turns) == 1 else chosen.own_name):
        raise AssertionError(f"The tracker puts {new.text!r} in {chosen.own_name!r}, and this sum says {winner!r}.")
    return Weighed(new.text, bar, tuple(clue if clue in can_win else Clues(clue.work, 0, 0, 0, 0) for clue in clues), winner)


def _shared_files(new: Turn, thread: Thread, threads: Sequence[Thread]) -> float:
    users = Counter(path for other in threads for path in {path for told in other.turns for path in told.files})
    values = {path: involvement / (1 + users[path]) for path, involvement in new.files.items()}
    total = sum(values.values())
    return sum(value * thread.topic.knows_file(path) for path, value in values.items()) / total if total else 0.0
