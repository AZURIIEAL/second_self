"""A renamed folder is still the same project, and keeps its past."""

from collections.abc import Iterable, Mapping
from dataclasses import replace

from second_self.work.domain.models.turn import Turn
from second_self.work.domain.services.paths import is_within


def relocate(turns: Iterable[Turn], moves: Mapping[str, str]) -> list[Turn]:
    """The same turns, with every path as it is today."""
    return [
        replace(
            turn,
            project=path_today(turn.project, moves),
            files={path_today(path, moves): involvement for path, involvement in turn.files.items()},
            changed=tuple(path_today(path, moves) for path in turn.changed),
        )
        for turn in turns
    ]


def path_today(path: str, moves: Mapping[str, str]) -> str:
    for _ in moves:  # a folder can have moved more than once, but never in circles
        old = next((folder for folder in moves if is_within(path, folder)), None)
        if old is None:
            break
        path = moves[old] + path[len(old) :]
    return path
