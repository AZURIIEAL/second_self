from second_self.team.application.shared_projects import SharedProjects
from second_self.team.domain.models.greeting import Greeting
from second_self.team.domain.models.group import Group
from second_self.team.domain.models.member import Member


class OwnGreeting:
    """What this computer tells others about itself."""

    def __init__(self, projects: SharedProjects, computer: str) -> None:
        self._projects = projects
        self._computer = computer

    def for_member(self, group: Group, member: Member) -> Greeting:
        return self._greeting(group, tuple(self._projects.named()) if member.let_in else ())

    def for_stranger(self, group: Group) -> Greeting:
        """Nobody is told what there is before they are in the group."""
        return self._greeting(group, ())

    def _greeting(self, group: Group, projects: tuple[str, ...]) -> Greeting:
        return Greeting(group.me, self._computer, group.port, projects, group.rule)
