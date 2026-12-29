"""Sort turns into threads: which piece of work does each thing you say belong to?

Turns are placed in the order they happened, using only what was known by then. No
single clue is trusted: words, files, the session, and how recently the thread was
touched each add to a score, and a new thread starts when none is convincing.
"""

from collections import defaultdict
from collections.abc import Iterable, Mapping

from second_self.work.domain.models.ids import SessionId, ThreadId, TurnId
from second_self.work.domain.models.thread import Thread
from second_self.work.domain.models.turn import Turn
from second_self.work.domain.models.weights import Weights
from second_self.work.domain.models.wording import Wording
from second_self.work.domain.services.vocabulary import Vocabulary
from second_self.work.domain.services.word_pieces import wording_of

_LONG_BREAK = 6 * 3600  # seconds: long enough to have slept
_LONG_MESSAGE = 15  # words


class Tracker:
    def __init__(self, weights: Weights | None = None, corrections: Mapping[TurnId, ThreadId] | None = None) -> None:
        self.threads: dict[ThreadId, Thread] = {}
        self.placed: dict[TurnId, ThreadId] = {}
        self.tick = 0
        self._weights = weights or Weights()
        self._corrections = corrections or {}
        self._vocabulary = Vocabulary()
        self._session_last: dict[SessionId, tuple[ThreadId, float]] = {}
        self._session_seen: dict[SessionId, set[ThreadId]] = defaultdict(set)
        self._file_threads: dict[str, set[ThreadId]] = defaultdict(set)

    def place(self, turn: Turn, wording: Wording | None = None) -> Thread:
        wording = wording or wording_of(turn)
        self.tick += 1
        self._vocabulary.learn(wording)
        weighed = Wording(self._vocabulary.weigh(wording.said), self._vocabulary.weigh(wording.reply))
        chosen = self._corrections.get(turn.id) or self._best(turn, weighed) or ThreadId(turn.id)
        thread = self.threads.get(chosen)
        if thread is None:
            thread = self.threads[chosen] = Thread(id=chosen, project=turn.project)
        thread.add(turn, self.tick, self._weights.memory, weighed.said, weighed.reply)
        for path in turn.files:
            self._file_threads[path].add(chosen)
        self._session_last[turn.session] = (chosen, turn.at)
        self._session_seen[turn.session].add(chosen)
        self.placed[turn.id] = chosen
        return thread

    def _best(self, turn: Turn, wording: Wording) -> ThreadId | None:
        """The most convincing thread, or None when the turn opens new work."""
        w = self._weights
        before = self._session_last.get(turn.session)
        last, last_at = before if before else (None, turn.at)
        seen = self._session_seen[turn.session]
        substance = min(1.0, len(turn.text.split()) / _LONG_MESSAGE)
        bar = w.new + w.substance * substance
        if last is None:
            bar += w.new_session
        else:
            bar *= 1 - w.brevity * (1 - substance)
        rest = min(1.0, (turn.at - last_at) / _LONG_BREAK)
        best, best_score = None, bar
        for thread in self.threads.values():
            if thread.project != turn.project:
                # Work elsewhere is a different piece of work, unless the turn names no
                # files at all and simply continues the conversation.
                if thread.id != last or turn.files:
                    continue
            score = w.fresh / (1 + (self.tick - thread.last_tick) / 5)
            if thread.id == last:
                score += w.same_session * (1 - w.pause * rest)
            elif thread.id in seen:
                score += w.seen_in_session
            score += w.files * self._shared_files(turn, thread)
            score += w.words * substance**0.5 * thread.topic.resembles(wording.said)
            score += w.reply * thread.topic.resembles(wording.reply)
            if score > best_score:
                best, best_score = thread.id, score
        return best

    def _shared_files(self, turn: Turn, thread: Thread) -> float:
        """How much of what this turn touched already belongs to the thread.

        A file that every thread touches, like a readme, says little.
        """
        total = shared = 0.0
        for path, involvement in turn.files.items():
            value = involvement / (1 + len(self._file_threads[path]))
            total += value
            shared += value * thread.topic.knows_file(path)
        return shared / total if total else 0.0


def track(
    turns: Iterable[Turn],
    weights: Weights | None = None,
    corrections: Mapping[TurnId, ThreadId] | None = None,
    wordings: Mapping[TurnId, Wording] | None = None,
) -> Tracker:
    """Place every turn. `wordings` saves work when the same turns are tracked many times."""
    tracker = Tracker(weights, corrections)
    for turn in turns:
        tracker.place(turn, wordings.get(turn.id) if wordings else None)
    return tracker
