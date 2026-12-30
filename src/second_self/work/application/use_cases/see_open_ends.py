from collections.abc import Iterable, Iterator, Mapping, Sequence

from second_self.work.application.dto.open_end import OpenEnd
from second_self.work.application.errors import NothingRemembered
from second_self.work.application.picture_reader import PictureReader
from second_self.work.application.work_picture import WorkPicture
from second_self.work.domain.models.changed_file import ChangedFile
from second_self.work.domain.models.project import Project
from second_self.work.domain.models.turn import Turn
from second_self.work.domain.models.working_tree import WorkingTree
from second_self.work.domain.ports.agent_watcher import AgentWatcher
from second_self.work.domain.ports.settled_repository import SettledRepository
from second_self.work.domain.ports.working_trees import WorkingTrees
from second_self.work.domain.services.open_questions import open_questions
from second_self.work.domain.services.own_work import at_work_in, done_alone


class SeeOpenEnds:
    """What was left open? The latest first."""

    def __init__(
        self, pictures: PictureReader, trees: WorkingTrees, watcher: AgentWatcher, settled: SettledRepository
    ) -> None:
        self._pictures = pictures
        self._trees = trees
        self._watcher = watcher
        self._settled = settled

    def execute(self, folder: str | None = None) -> list[OpenEnd]:
        """With a folder, only what is open in the project that folder is in."""
        try:
            picture = self._pictures.read()
        except NothingRemembered:
            return []
        projects = [project for project in picture.projects if project.is_work]
        if folder is not None:
            here = picture.project_at(folder)
            projects = [project for project in projects if project.path == here]
        trees = self._trees.look(project.path for project in projects)
        found = [
            *self._questions(picture, projects, trees),
            *_changes(projects, trees, picture.turns),
            *_failing_tests(picture, projects),
        ]
        return sorted(found, key=lambda end: -end.at)

    def _questions(
        self, picture: WorkPicture, projects: Iterable[Project], trees: Mapping[str, WorkingTree]
    ) -> Iterator[OpenEnd]:
        paths = {project.path for project in projects}
        going_on = {agent.session for agent in self._watcher.running()}
        for turn, thread in open_questions(picture.threads, trees, going_on, self._settled.all()):
            if turn.project in paths:
                about = turn.before_asking
                yield OpenEnd("question", turn.project, turn.ended, turn.questions, about, (), (), thread.id, turn.id)


def _changes(projects: Iterable[Project], trees: Mapping[str, WorkingTree], turns: Sequence[Turn]) -> Iterator[OpenEnd]:
    for project in projects:
        tree = trees.get(project.path)
        if tree is None or not tree.changed_since(project.turns[0].at):
            continue
        there = at_work_in(project.path, turns)
        files = sorted(tree.changed, key=lambda file: -(file.at or 0))
        by_hand = [file for file in files if file.at is not None and done_alone(file.at, there)]
        names, own = (tuple(_inside(project.path, file) for file in some) for some in (files, by_hand))
        yield OpenEnd("changes", project.path, files[0].at or 0, (), "", names, own, None, None)


def _failing_tests(picture: WorkPicture, projects: Iterable[Project]) -> Iterator[OpenEnd]:
    for project in projects:
        if project.is_failing():
            turn = next(turn for turn in reversed(project.turns) if turn.tests_failing)
            thread = picture.find_thread(turn.id)
            yield OpenEnd("tests", project.path, turn.ended, (), "", (), (), thread.id, None)


def _inside(project: str, file: ChangedFile) -> str:
    return file.path.removeprefix(project + "/")
