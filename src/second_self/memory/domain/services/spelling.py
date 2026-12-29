from collections import Counter, defaultdict
from collections.abc import Iterable
from typing import Final

_ALIKE: Final = 0.5  # how much of two words must overlap to be taken for the same one
_SLIP: Final = 0.7  # how sure it is that one wrong letter was a slip
_LONG: Final = 4  # letters: shorter words are too often one letter apart by accident
_AT_MOST: Final = 8  # words tried for one that was asked


class Spelling:
    """Finds known words that look like a given one, so that "teh memmory" still finds "the memory".

    Two ways of being alike count: one letter that is wrong, missing, extra or swapped
    with its neighbour ("strpie", "stripe"), and sharing most of their pieces ("train",
    "training").
    """

    def __init__(self, words: Iterable[str]) -> None:
        self._pieces: dict[str, set[str]] = defaultdict(set)
        self._slips: dict[str, set[str]] = defaultdict(set)
        for word in words:
            for piece in _pieces(word):
                self._pieces[piece].add(word)
            for form in _without_a_letter(word):
                self._slips[form].add(word)

    def like(self, word: str) -> list[tuple[str, float]]:
        """Known words that could be meant, with how sure that is: 1.0 for the word itself."""
        found: dict[str, float] = {}
        pieces = _pieces(word)
        for other, shared in Counter(o for piece in pieces for o in self._pieces.get(piece, ())).items():
            overlap = 2 * shared / (len(pieces) + len(_pieces(other)))
            if overlap >= _ALIKE:
                found[other] = 0.8 * overlap * overlap
        for form in _without_a_letter(word):
            for other in self._slips.get(form, ()):
                found[other] = 1.0 if other == word else max(_SLIP, found.get(other, 0.0))
        return sorted(found.items(), key=lambda pair: (-pair[1], pair[0]))[:_AT_MOST]


def _pieces(word: str) -> set[str]:
    padded = f"^{word}$"
    return {padded[i : i + 3] for i in range(len(padded) - 2)}


def _without_a_letter(word: str) -> set[str]:
    """The word, and each way to leave out one letter. Words one slip apart have one of these in common."""
    return {word} | ({word[:i] + word[i + 1 :] for i in range(len(word))} if len(word) >= _LONG else set())
