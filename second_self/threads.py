"""Sort turns into threads: which piece of work does each thing you say belong to?

A thread is one piece of work. It can run over several sessions, and one session can
hold several threads. Turns are placed in the order they happened, using only what was
known by then. No single clue is trusted: words, files, the session, and how recently
the thread was touched each add to a score, and a new thread starts when none is
convincing.
"""

import math
import random
import re
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass, field, fields, replace

from .history import Turn


@dataclass
class Weights:
    """How far each clue is trusted. Fitted to real history by `fit`, not fixed by hand."""

    same_session: float = 0.82  # the thread this session was just on
    pause: float = 0.51  # how much of that trust a long break takes away
    seen_in_session: float = 0.19  # a thread this session was on earlier
    fresh: float = 0.16  # touched by the last few turns, in any session
    files: float = 0.92
    words: float = 1.39
    reply: float = 1.43  # how the agent described the work
    new: float = 0.95  # how convincing a thread must be for a turn to join it
    new_session: float = -0.3  # added to `new` for the first turn of a session
    substance: float = 0.4  # added to `new` for a long message, which could open new work
    memory: float = 0.8  # how much of a thread's description survives each new turn
    brevity: float = 1.07  # how much a short message ("continue", "push it") lowers `new`


@dataclass
class Thread:
    id: str  # the id of the turn that opened it, so it survives a rebuild
    project: str
    turns: list[Turn] = field(default_factory=list)
    ticks: list[int] = field(default_factory=list)  # position of each turn in all activity
    files: Counter = field(default_factory=Counter)
    words: dict[str, float] = field(default_factory=dict)
    length: float = 0.0  # squared length of `words`, kept up to date to make matching cheap
    loudness: float = 1.0  # what a clue added now weighs, compared with one from the first turn

    def add(self, turn: Turn, tick: int, memory: float, *vectors: dict[str, float]) -> None:
        """Describe the thread by what it has been about lately.

        If everything it ever touched counted equally, a long thread would resemble
        everything and swallow its neighbours. Newer clues are made louder, which is
        the same as fading the old ones but does not require touching them.
        """
        self.loudness /= min(1.0, max(0.3, memory))
        self.turns.append(turn)
        self.ticks.append(tick)
        for path, weight in turn.files.items():
            self.files[path] += weight * self.loudness
        for vector in vectors:
            for gram, value in vector.items():
                value *= self.loudness
                old = self.words.get(gram, 0.0)
                self.words[gram] = old + value
                self.length += value * (2 * old + value)


def grams(text: str) -> Counter:
    """Pieces of words, so that "teh diagarms" still resembles "the diagrams"."""
    found: Counter = Counter()
    for word in re.findall(r"[a-z0-9]+", text.lower()[:1500]):
        padded = f"^{word}$"
        if len(padded) <= 4:
            found[padded] += 1
        for i in range(len(padded) - 3):
            found[padded[i : i + 4]] += 1
    return Counter({g: 1 + math.log(n) for g, n in found.items()})


class Tracker:
    def __init__(self, weights: Weights | None = None, corrections: dict[str, str] | None = None):
        self.w = weights or Weights()
        self.corrections = corrections or {}  # turn id -> thread id, as decided by the developer
        self.threads: dict[str, Thread] = {}
        self.placed: dict[str, str] = {}
        self.tick = 0
        self._session_last: dict[str, tuple[str, float]] = {}
        self._session_seen: dict[str, set[str]] = defaultdict(set)
        self._word_seen: Counter = Counter()
        self._file_threads: dict[str, set[str]] = defaultdict(set)

    def place(self, turn: Turn, pieces: tuple[Counter, Counter] | None = None) -> Thread:
        said, reply = pieces or (grams(turn.text), grams(turn.reply))
        self._word_seen.update(said.keys() | reply.keys())
        self.tick += 1
        said, reply = self._weigh(said), self._weigh(reply)
        chosen = self.corrections.get(turn.id) or self._best(turn, said, reply) or turn.id
        thread = self.threads.get(chosen)
        if thread is None:
            thread = self.threads[chosen] = Thread(chosen, turn.project)
        thread.add(turn, self.tick, self.w.memory, said, reply)
        for path in turn.files:
            self._file_threads[path].add(chosen)
        self._session_last[turn.session] = (chosen, turn.at)
        self._session_seen[turn.session].add(chosen)
        self.placed[turn.id] = chosen
        return thread

    def _best(self, turn: Turn, said: dict[str, float], reply: dict[str, float]) -> str | None:
        w = self.w
        last, last_at = self._session_last.get(turn.session, (None, turn.at))
        seen = self._session_seen[turn.session]
        substance = min(1.0, len(turn.text.split()) / 15)
        bar = w.new + w.substance * substance
        if last is None:
            bar += w.new_session
        else:
            bar *= 1 - w.brevity * (1 - substance)
        rest = min(1.0, (turn.at - last_at) / (6 * 3600))  # 1.0: long enough to have slept
        best, best_score = None, bar
        for thread in self.threads.values():
            if thread.project != turn.project:
                # Work elsewhere is a different piece of work, unless the turn names no
                # files at all and simply continues the conversation.
                if thread.id != last or turn.files:
                    continue
            score = w.fresh / (1 + (self.tick - thread.ticks[-1]) / 5)
            if thread.id == last:
                score += w.same_session * (1 - w.pause * rest)
            elif thread.id in seen:
                score += w.seen_in_session
            score += w.files * self._file_match(turn, thread)
            score += w.words * substance**0.5 * _word_match(said, thread)
            score += w.reply * _word_match(reply, thread)
            if score > best_score:
                best, best_score = thread.id, score
        return best

    def _file_match(self, turn: Turn, thread: Thread) -> float:
        """How much of what this turn touched already belongs to the thread.

        A file that every thread touches, like a readme, says little.
        """
        total = shared = 0.0
        for path, weight in turn.files.items():
            value = weight / (1 + len(self._file_threads[path]))
            total += value
            shared += value * min(1.0, thread.files[path] / thread.loudness)
        return shared / total if total else 0.0

    def _weigh(self, pieces: Counter) -> dict[str, float]:
        """Rare pieces say more about the topic than common ones."""
        weighed = {g: n * (math.log((1 + self.tick) / (1 + self._word_seen[g])) + 0.1) for g, n in pieces.items()}
        size = math.sqrt(sum(v * v for v in weighed.values()))
        return {g: v / size for g, v in weighed.items()} if size else {}


def _word_match(vector: dict[str, float], thread: Thread) -> float:
    if not vector or not thread.length:
        return 0.0
    words = thread.words
    return sum(v * words[g] for g, v in vector.items() if g in words) / math.sqrt(thread.length)


def track(turns: list[Turn], weights: Weights | None = None, corrections: dict[str, str] | None = None,
          pieces: dict[str, tuple[Counter, Counter]] | None = None) -> Tracker:  # fmt: skip
    tracker = Tracker(weights, corrections)
    for turn in turns:
        tracker.place(turn, pieces.get(turn.id) if pieces else None)
    return tracker


def agreement(placed: dict[str, str], truth: dict[str, str]) -> dict[str, float]:
    """B-cubed: for a typical turn, how pure is its thread, and how complete?

    Purity falls when different work is mixed together. Completeness falls when one
    piece of work is split into several.
    """
    ids = [i for i in truth if i in placed]
    ours, theirs = defaultdict(set), defaultdict(set)
    for i in ids:
        ours[placed[i]].add(i)
        theirs[truth[i]].add(i)
    pure = sum(len(ours[placed[i]] & theirs[truth[i]]) / len(ours[placed[i]]) for i in ids) / len(ids)
    whole = sum(len(ours[placed[i]] & theirs[truth[i]]) / len(theirs[truth[i]]) for i in ids) / len(ids)
    return {"score": 2 * pure * whole / (pure + whole), "pure": pure, "complete": whole}


def fit(turns: list[Turn], truth: dict[str, str], start: Weights | None = None, rounds: int = 400,
        seed: int = 7) -> Weights:  # fmt: skip
    """Adjust the weights until the threads agree with the truth as well as they can.

    A plain random walk: try a small change, keep it if it helps. The pull towards the
    starting weights keeps a few unusual examples from bending everything.
    """
    rng = random.Random(seed)
    start = start or Weights()
    pieces = {t.id: (grams(t.text), grams(t.reply)) for t in turns}
    names = [f.name for f in fields(Weights)]
    projects: dict[str, dict[str, str]] = defaultdict(dict)
    for t in turns:
        if t.id in truth:
            projects[t.project][t.id] = truth[t.id]

    def value(w: Weights) -> float:
        drift = sum((getattr(w, n) - getattr(start, n)) ** 2 for n in names)
        placed = track(turns, w, pieces=pieces).placed
        # Projects count equally, so that one big project cannot decide everything.
        scores = [agreement(placed, part)["score"] for part in projects.values()]
        return sum(scores) / len(scores) - 0.005 * drift

    best, best_value = start, value(start)
    for i in range(rounds):
        size = 0.6 * (1 - i / rounds) + 0.05
        change = {n: getattr(best, n) + rng.gauss(0, size) for n in rng.sample(names, rng.choice((1, 2, 3)))}
        trial = replace(best, **change)
        trial_value = value(trial)
        if trial_value > best_value:
            best, best_value = trial, trial_value
    return best


def as_dict(weights: Weights) -> dict[str, float]:
    return {k: round(v, 4) for k, v in asdict(weights).items()}
