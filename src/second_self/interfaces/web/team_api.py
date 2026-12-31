"""What the page can do with the others in the group.

These may be asked for at any time, also while the memory is busy: somebody can be asking at the
same moment, and joining a group waits for another computer. So each has the database to itself.
"""

from collections.abc import Callable, Mapping
from dataclasses import replace
from functools import partial
from typing import Final

from second_self.interfaces.arguments import WrongValue, optional_text, required_text
from second_self.interfaces.network.door import OpenTeam
from second_self.interfaces.network.doorkeeper import Doorkeeper
from second_self.interfaces.web.given import Given, whole_number, yes_or_no
from second_self.team.application.team_actions import TeamActions

_MYSELF: Final = "me"  # the developer, who looks at what the others see of them


class TeamApi:
    def __init__(self, team: OpenTeam, doorkeeper: Doorkeeper) -> None:
        self._team = team
        self._doorkeeper = doorkeeper
        self.questions: Mapping[str, Callable[[Given], object]] = {
            "team": self._see,
            "log": self._read_log,
            "team/look": self._look,
            "team/chat": self._chat,
            "team/search": self._search,
        }
        changes: dict[str, Callable[[TeamActions, Given], None]] = {
            "lock": lambda team, given: team.lock.execute(required_text(given, "project"), yes_or_no(given, "locked")),
            "team/start": lambda team, given: team.start.execute(required_text(given, "name"), required_text(given, "me")),
            "team/join": lambda team, given: team.join.execute(required_text(given, "code"), required_text(given, "me")),
            "team/leave": lambda team, given: team.leave.execute(),
            "team/invite": lambda team, given: team.invite.execute(),
            "team/uninvite": lambda team, given: team.invite.take_back(),
            "team/let-in": lambda team, given: team.judge.let_in(required_text(given, "id")),
            "team/remove": lambda team, given: team.judge.remove(required_text(given, "id")),
            "team/rule": lambda team, given: team.rules.execute(required_text(given, "rule")),
            "team/chats": lambda team, given: team.share_chats.execute(yes_or_no(given, "shared")),
            "team/limits": lambda team, given: team.rules.limit(
                whole_number(given, "a_day"), whole_number(given, "longest")
            ),
            "team/stop": lambda team, given: team.stop.execute(required_text(given, "id")),
            "team/send": lambda team, given: team.decide.send(required_text(given, "id"), required_text(given, "text")),
            "team/decline": lambda team, given: team.decide.decline(required_text(given, "id")),
            "team/correct": lambda team, given: team.decide.correct(
                required_text(given, "id"), required_text(given, "text")
            ),
        }
        self.changes: Mapping[str, Callable[[Given], object]] = {
            name: partial(self._change, change) for name, change in changes.items()
        }

    def _see(self, given: Given) -> object:
        with self._team() as team:
            return replace(team.see.execute(), problem=self._doorkeeper.problem)

    def _read_log(self, given: Given) -> object:
        with self._team() as team:
            return team.read_log.execute(
                part=optional_text(given, "part") or "all",
                person=optional_text(given, "person") or "",
                words=optional_text(given, "words") or "",
                before=_moment(optional_text(given, "before")),
            )

    def _look(self, given: Given) -> object:
        person, known = required_text(given, "person"), optional_text(given, "known") or ""
        with self._team() as team:
            if person == _MYSELF:
                return team.preview.look(known)
            return team.look.look(person, known, optional_text(given, "reading") is not None)

    def _chat(self, given: Given) -> object:
        person, work = required_text(given, "person"), required_text(given, "work")
        with self._team() as team:
            return team.preview.chat(work) if person == _MYSELF else team.look.chat(person, work)

    def _search(self, given: Given) -> object:
        person, words = required_text(given, "person"), required_text(given, "words")
        with self._team() as team:
            return team.preview.search(words) if person == _MYSELF else team.look.search(person, words)

    def _change(self, change: Callable[[TeamActions, Given], None], given: Given) -> object:
        with self._team() as team:
            change(team, given)
        self._doorkeeper.nudge()  # a door may have to open or close, and others may have to hear of it
        return None


def _moment(value: str | None) -> float | None:
    try:
        return float(value) if value else None
    except ValueError:
        raise WrongValue("'before' has to be a moment.") from None
