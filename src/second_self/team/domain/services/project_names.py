"""What projects are called outside this computer: by their folder, never by the whole path."""

from collections import Counter
from collections.abc import Iterable, Mapping
from typing import Final

_HOME: Final = "home folder"


def names_of(projects: Iterable[str], home: str = "") -> dict[str, str]:
    """Name -> project. Two folders with the same name are told apart by the folder they are in.

    The folder `home` has the name of the account, which is nobody's business, so it is called something else.
    """
    left = list(dict.fromkeys(projects))
    known = {project: _HOME + project[len(home) :] if home and f"{project}/".startswith(f"{home}/") else project for project in left}
    named: dict[str, str] = {}
    parts = 1
    while left:
        names = {project: "/".join(known[project].split("/")[-parts:]) for project in left}
        often = Counter(names.values())
        clear = [project for project in left if often[names[project]] == 1 or parts > known[project].count("/")]
        named |= {names[project]: project for project in clear}
        left = [project for project in left if project not in clear]
        parts += 1
    return named


def find_project(name: str, projects: Iterable[str], home: str = "") -> str | None:
    """The one project that is called this, however it is written."""
    wanted = name.strip().strip("/").lower()
    found = [project for known, project in names_of(projects, home).items() if known.lower() == wanted]
    return found[0] if len(found) == 1 else None


def place_of(path: str, named: Mapping[str, str]) -> str:
    """A file as others know it: the name of its project, and where in it. Of any other file only what it is called."""
    inside = [(project, name) for name, project in named.items() if path.startswith(f"{project}/")]
    if not inside:
        return f"elsewhere/{path.rsplit('/', 1)[-1]}"
    project, name = max(inside, key=lambda pair: len(pair[0]))
    return f"{name}/{path[len(project) + 1 :]}"
