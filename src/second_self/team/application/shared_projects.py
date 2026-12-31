from second_self.team.application.dto.shared_project import SharedProject
from second_self.team.domain.models.access import Access
from second_self.team.domain.ports.access_repository import AccessRepository
from second_self.team.domain.services.project_names import find_project, names_of
from second_self.work.application.use_cases.find_today import FindToday
from second_self.work.application.use_cases.list_projects import ListProjects


class SharedProjects:
    """Which projects there are, and which of them others may ask about."""

    def __init__(self, access: AccessRepository, projects: ListProjects, find_today: FindToday, home: str = "") -> None:
        """`home` is the folder of the developer's account, whose name others do not get to know."""
        self._home = home
        self._access = access
        self._projects = projects
        self._find_today = find_today

    def access(self) -> Access:
        """A folder that was renamed since it was locked is still locked."""
        return Access(self._find_today.execute(self._access.locked()))

    def all(self) -> list[str]:
        return self._projects.execute()

    def open(self) -> list[str]:
        """The latest first."""
        return self.access().open_among(self.all())

    def overview(self) -> tuple[SharedProject, ...]:
        """For the developer, who decides about each of them."""
        access, names = self.access(), {path: name for name, path in names_of(self.all(), self._home).items()}
        return tuple(SharedProject(path, names[path], not access.allows(path)) for path in self.all())

    def named(self) -> dict[str, str]:
        """The open ones, by what they are called outside this computer."""
        return names_of(self.open(), self._home)

    def find(self, name: str, only_open: bool = True) -> str | None:
        return find_project(name, self.open() if only_open else self.all(), self._home)

    def lock(self, project: str, at: float) -> None:
        self._access.lock(project, at)

    def unlock(self, project: str) -> None:
        for locked in self._access.locked():
            if project in self._find_today.execute([locked]):
                self._access.unlock(locked)
