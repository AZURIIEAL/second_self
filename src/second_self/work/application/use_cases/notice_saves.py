from collections.abc import Callable

from second_self.work.application.errors import NothingRemembered
from second_self.work.application.picture_reader import PictureReader
from second_self.work.domain.models.save_point import SavePoint
from second_self.work.domain.ports.save_point_repository import SavePointRepository
from second_self.work.domain.ports.working_trees import WorkingTrees


class NoticeSaves:
    """See whether changes that looked uncommitted have been committed since.

    History only shows commits that an agent typed out. The project itself knows better.
    """

    def __init__(
        self, pictures: PictureReader, trees: WorkingTrees, saves: SavePointRepository, clock: Callable[[], float]
    ) -> None:
        self._pictures = pictures
        self._trees = trees
        self._saves = saves
        self._clock = clock

    def execute(self) -> None:
        try:
            threads = self._pictures.read().threads
        except NothingRemembered:
            return
        now = self._clock()  # before looking: what is changed meanwhile counts as changed later
        for project, tree in self._trees.look({t.project for t in threads if t.is_uncommitted()}).items():
            if tree.is_clean:
                self._saves.save(SavePoint(project, now))
