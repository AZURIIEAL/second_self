from collections.abc import Sequence

from second_self.team.application.use_cases.find_key import INVITED
from second_self.team.domain.errors import Unreachable
from second_self.team.domain.models.greeting import Greeting
from second_self.team.domain.models.ids import LetterId
from second_self.team.domain.models.invitation import Invitation
from second_self.team.domain.models.meeting import Meeting
from second_self.team.domain.models.member import Member
from second_self.team.domain.models.question import Question
from second_self.team.domain.models.reply import Reply
from second_self.team.domain.models.welcome import Welcome
from second_self.team.domain.ports.colleagues import Colleagues
from second_self.team.infrastructure.network.calling import open_line, reach, talk
from second_self.team.infrastructure.network.decoding import greeting_in, introduction_in, letters_in, reply_in
from second_self.team.infrastructure.raw import items, mapping, text

class NetworkColleagues(Colleagues):
    """Talks to the door of another Second Self: one message there, one or two back, and the line is closed."""

    def join(self, invitation: Invitation, me: Greeting) -> Welcome:
        line = open_line(invitation.address, invitation.port, INVITED, invitation.secret)
        found = talk(line, {"what": "join", "hello": _said(me)})
        host = introduction_in(mapping(found.get("host")), invitation.address)
        if host is None:
            raise Unreachable("What came back made no sense.")
        others = [introduction_in(mapping(other)) for other in items(found.get("others"))]
        return Welcome(text(found.get("group")), host, tuple(other for other in others if other))

    def greet(self, member: Member, me: Greeting) -> Meeting:
        found = reach(member, {"what": "greet", "hello": _said(me)})
        return Meeting(greeting_in(mapping(found.get("hello"))), letters_in(found.get("post"), member))

    def received(self, member: Member, letters: Sequence[LetterId]) -> None:
        reach(member, {"what": "received", "letters": list(letters)})

    def ask(self, member: Member, question: Question) -> Reply:
        asked = {"id": question.id, "project": question.project, "question": question.text, "branch": question.branch}
        return reply_in(reach(member, {"what": "ask", "asked": asked}))

    def part(self, member: Member) -> None:
        reach(member, {"what": "part"})


def _said(greeting: Greeting) -> dict[str, object]:
    return {
        "name": greeting.name,
        "computer": greeting.computer,
        "port": greeting.port,
        "projects": list(greeting.projects),
        "rule": greeting.rule.value,
    }
