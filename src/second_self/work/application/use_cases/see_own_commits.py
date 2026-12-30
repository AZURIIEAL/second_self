from second_self.work.application.dto.own_commit import OwnCommit
from second_self.work.application.errors import NothingRemembered
from second_self.work.application.picture_reader import PictureReader
from second_self.work.domain.ports.commit_log import CommitLog
from second_self.work.domain.services.own_work import at_work_in, done_alone


class SeeOwnCommits:
    """What did the developer commit without an agent, since agents first worked there? The latest first."""

    def __init__(self, pictures: PictureReader, commits: CommitLog) -> None:
        self._pictures = pictures
        self._commits = commits

    def execute(self, folder: str | None = None) -> list[OwnCommit]:
        """With a folder, only in the project that folder is in."""
        try:
            picture = self._pictures.read()
        except NothingRemembered:
            return []
        projects = [project for project in picture.projects if project.is_work]
        if folder is not None:
            here = picture.project_at(folder)
            projects = [project for project in projects if project.path == here]
        found: list[OwnCommit] = []
        for path, commits in self._commits.since({project.path: project.turns[0].at for project in projects}).items():
            there = at_work_in(path, picture.turns)
            found += [OwnCommit(path, made.at, made.subject) for made in commits if done_alone(made.at, there)]
        return sorted(found, key=lambda commit: -commit.at)
