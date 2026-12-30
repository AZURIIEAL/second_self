import math
from collections import Counter, defaultdict
from collections.abc import Sequence
from typing import Final

from second_self.memory.domain.models.match import Match
from second_self.memory.domain.models.memory import Memory
from second_self.memory.domain.models.thread_match import ThreadMatch
from second_self.memory.domain.services.spelling import Spelling
from second_self.memory.domain.services.words import telling_words

# How much a word counts, by where it stands. Compared with others in evaluation/recall.py.
_ASKED: Final = 2.0
_OUTCOME: Final = 1.0
_DECIDED: Final = 1.0
_PLACES: Final = 0.3

_REPEATING: Final = 1.2  # how soon repeating a word stops adding anything
_LENGTH: Final = 0.6  # how much a long text is held back
COVERED: Final = 0.2  # with less in common, it is found by chance


class MemorySearch:
    """Finds memories by their words (BM25), forgiving misspelled ones."""

    def __init__(self, memories: Sequence[Memory], covering: float = COVERED) -> None:
        """`covering` is the share of a question that a memory must speak to."""
        self._memories = memories
        self._covering = covering
        self._strength: dict[str, dict[int, float]] = defaultdict(dict)  # word -> memory -> how present it is
        for weight, texts in (
            (_ASKED, [memory.asked for memory in memories]),
            (_OUTCOME, [memory.outcome for memory in memories]),
            (_DECIDED, [memory.decided for memory in memories]),
            (_PLACES, [memory.places for memory in memories]),
        ):
            self._read(weight, [telling_words(text) for text in texts])
        self._spelling = Spelling(self._strength)

    def threads(self, question: str) -> list[ThreadMatch]:
        """Pieces of work that answer the question, the best first."""
        by_thread: dict[str, list[Match]] = defaultdict(list)
        for match in self.matches(question):
            by_thread[match.memory.thread].append(match)
        found = [ThreadMatch(thread, tuple(matches)) for thread, matches in by_thread.items()]
        return sorted(found, key=lambda thread: -thread.score)

    def matches(self, question: str) -> list[Match]:
        """Single memories that answer the question, the best first."""
        words = dict.fromkeys(telling_words(question))
        scores: dict[int, float] = defaultdict(float)
        covered: dict[int, float] = defaultdict(float)
        whole = 0.0
        for word in words:
            alike = self._spelling.like(word)
            # A misspelled word is as telling as the word that was most likely meant.
            telling = self._rarity(alike[0][0] if alike else word)
            whole += telling
            best: dict[int, float] = {}
            for known, sureness in alike:
                for index, strength in self._strength[known].items():
                    worth = sureness * self._rarity(known) * strength * (_REPEATING + 1) / (strength + _REPEATING)
                    best[index] = max(best.get(index, 0.0), worth)
            for index, worth in best.items():
                scores[index] += worth
                covered[index] += telling
        found = [Match(self._memories[i], score, covered[i] / whole) for i, score in scores.items()]
        return sorted((match for match in found if match.covers >= self._covering), key=lambda match: -match.score)

    def _read(self, weight: float, texts: Sequence[Sequence[str]]) -> None:
        usual = sum(map(len, texts)) / len(texts) if any(texts) else 1.0
        for index, words in enumerate(texts):
            size = 1 - _LENGTH + _LENGTH * len(words) / usual
            for word, count in Counter(words).items():
                present = self._strength[word]
                present[index] = present.get(index, 0.0) + weight * count / size

    def _rarity(self, word: str) -> float:
        """A word that few memories have says more. One that none has says the most."""
        having = len(self._strength[word]) if word in self._strength else 0
        return math.log(1 + (len(self._memories) - having + 0.5) / (having + 0.5))
