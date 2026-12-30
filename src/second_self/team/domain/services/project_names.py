"""What projects are called outside this computer: by their folder, never by the whole path."""

from collections import Counter
from collections.abc import Iterable


def names_of(projects: Iterable[str]) -> dict[str, str]:
    """Name -> project. Two folders with the same name are told apart by the folder they are in."""
    left = list(dict.fromkeys(projects))
    named: dict[str, str] = {}
    parts = 1
    while left:
        names = {project: "/".join(project.split("/")[-parts:]) for project in left}
        often = Counter(names.values())
        clear = [project for project in left if often[names[project]] == 1 or parts > project.count("/")]
        named |= {names[project]: project for project in clear}
        left = [project for project in left if project not in clear]
        parts += 1
    return named


def find_project(name: str, projects: Iterable[str]) -> str | None:
    """The one project that is called this, however it is written."""
    wanted = name.strip().strip("/").lower()
    found = [project for known, project in names_of(projects).items() if known.lower() == wanted]
    return found[0] if len(found) == 1 else None
