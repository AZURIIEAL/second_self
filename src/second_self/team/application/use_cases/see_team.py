from collections.abc import Callable

from second_self.team.application.dto.group_view import GroupView
from second_self.team.application.dto.invitation_view import InvitationView
from second_self.team.application.dto.team_view import TeamView
from second_self.team.application.shared_projects import SharedProjects
from second_self.team.application.summaries import line_of, person_of
from second_self.team.domain.models.group import Group
from second_self.team.domain.ports.group_repository import GroupRepository
from second_self.team.domain.ports.invitation_repository import InvitationRepository
from second_self.team.domain.ports.log import Log
from second_self.team.domain.ports.member_repository import MemberRepository
from second_self.team.domain.ports.visit_repository import VisitRepository
from second_self.team.domain.services.invitation_code import write_code


class SeeTeam:
    """Who is there, what is locked, and what is being asked right now."""

    def __init__(
        self,
        group: GroupRepository,
        members: MemberRepository,
        invitations: InvitationRepository,
        projects: SharedProjects,
        log: Log,
        visits: VisitRepository,
        clock: Callable[[], float],
        suggest_name: Callable[[], str],
    ) -> None:
        self._group = group
        self._members = members
        self._invitations = invitations
        self._projects = projects
        self._log = log
        self._visits = visits
        self._clock = clock
        self._suggest_name = suggest_name

    def execute(self) -> TeamView:
        now, group, asked = self._clock(), self._group.load(), self._log.asked()
        unfinished = self._log.unfinished()
        invitation = self._invitations.current()
        return TeamView(
            group=_view(group) if group else None,
            people=tuple(
                person_of(member, now, asked.get(member.id, 0), self._visits.latest(member.id)) for member in self._members.all()
            ),
            invitation=InvitationView(write_code(invitation), invitation.until, invitation.address)
            if invitation and invitation.is_valid(now)
            else None,
            projects=self._projects.overview(),
            busy=tuple(line_of(question) for question in unfinished if question.is_open),
            waiting=sum(question.needs_developer for question in unfinished),
            suggested_name="" if group else self._suggest_name(),
        )


def _view(group: Group) -> GroupView:
    return GroupView(
        name=group.name, me=group.me, port=group.port, rule=group.rule.value, a_day=group.a_day, longest=group.longest,
        shares_chats=group.shares_chats,
    )  # fmt: skip
