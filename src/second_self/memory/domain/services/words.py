"""Cut text into the words that say what it is about."""

import re
from typing import Final

_COMMON: Final = frozenset(
    "a about all also an and are as at be but by can did do does for from had has have how i if in is it its just me my not"
    " of on or our so that the then there they this to us was we were what when where which who why will with would you"
    " your".split()
)


def telling_words(text: str) -> list[str]:
    return [word for word in re.findall(r"[^\W_]+", text.lower()) if word not in _COMMON]
