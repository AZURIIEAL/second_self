import math
from dataclasses import dataclass, field
from itertools import repeat
from operator import mul

from second_self.work.domain.models.vector import Vector


@dataclass
class Topic:
    """What a thread has been about lately.

    If everything it ever touched counted equally, a long thread would resemble
    everything and swallow its neighbours. Newer clues are made louder, which is the
    same as fading the old ones but does not require touching them.
    """

    files: dict[str, float] = field(default_factory=dict)
    words: dict[str, float] = field(default_factory=dict)
    length: float = 0.0  # squared length of `words`, kept up to date to make matching cheap
    loudness: float = 1.0  # what a clue added now weighs, compared with one from the first turn

    def add(self, files: Vector, texts: tuple[Vector, ...], memory: float) -> None:
        self.loudness /= min(1.0, max(0.3, memory))
        for path, involvement in files.items():
            self.files[path] = self.files.get(path, 0.0) + involvement * self.loudness
        for text in texts:
            for piece, strength in text.items():
                added = strength * self.loudness
                old = self.words.get(piece, 0.0)
                self.words[piece] = old + added
                self.length += added * (2 * old + added)

    def knows_file(self, path: str) -> float:
        return min(1.0, self.files.get(path, 0.0) / self.loudness)

    def resembles(self, text: Vector) -> float:
        if not text or not self.length:
            return 0.0
        # Runs for every thread and every turn, so it is written to loop inside Python itself.
        shared = sum(map(mul, text.values(), map(self.words.get, text, repeat(0.0))))
        return shared / math.sqrt(self.length)
