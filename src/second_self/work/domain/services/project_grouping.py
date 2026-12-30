"""See each project as a whole.

You rarely return to one exact task, but often to the project it was part of. A project
can still be close when every single task in it has faded.
"""

from collections.abc import Iterable

from second_self.work.domain.models.project import Project
from second_self.work.domain.models.thread import Thread


def group_by_project(threads: Iterable[Thread]) -> list[Project]:
    projects: dict[str, Project] = {}
    for thread in threads:
        project = projects.setdefault(thread.project, Project(path=thread.project))
        project.turns += thread.turns
        project.ticks += thread.ticks
        project.revisits += thread.revisits
        project.saves |= thread.saves
    for project in projects.values():
        order = sorted(range(len(project.ticks)), key=project.ticks.__getitem__)
        project.turns = [project.turns[i] for i in order]
        project.ticks = [project.ticks[i] for i in order]
    return list(projects.values())
