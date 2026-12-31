"""What is told word for word still does not say who the developer is, or where on this computer anything is."""

import re
from collections.abc import Callable, Collection
from typing import Final

from second_self.team.infrastructure.claude_code.traces import HIDDEN, path_pattern, without_person

_REST: Final = r"(?:[\\/]+[^\s`\"'<>|]*)?"
_TELLING: Final = re.compile(r"\w[-_.\d]\w|\w\d")  # a name such as "job-letters", and not an ordinary word such as "notes"


def discreet(text: str, hidden: Collection[str], personal: Callable[[], Collection[str]]) -> str:
    """`hidden` are the folders of locked projects. Their names go as well, unless they are words like any other."""
    for folder in hidden:
        text = re.sub(path_pattern(folder) + _REST, HIDDEN, text, flags=re.I)
        name = folder.rsplit("/", 1)[-1]
        if _TELLING.search(name):
            text = re.sub(rf"(?<!\w){re.escape(name)}(?!\w)", HIDDEN, text, flags=re.I)
    return without_person(text, personal())
