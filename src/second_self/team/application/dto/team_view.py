from dataclasses import dataclass

from second_self.team.application.dto.group_view import GroupView
from second_self.team.application.dto.invitation_view import InvitationView
from second_self.team.application.dto.log_line import LogLine
from second_self.team.application.dto.person import Person
from second_self.team.application.dto.shared_project import SharedProject


@dataclass(frozen=True, slots=True, kw_only=True)
class TeamView:
    """How things are with the others right now."""

    group: GroupView | None
    people: tuple[Person, ...]
    invitation: InvitationView | None
    projects: tuple[SharedProject, ...]  # all of them, the latest first
    busy: tuple[LogLine, ...]  # what is being asked at this moment, in both directions
    waiting: int  # questions that need the developer
    suggested_name: str
    problem: str = ""  # why nobody can reach this computer
