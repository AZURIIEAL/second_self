from collections.abc import Callable
from dataclasses import replace

from second_self.team.application.errors import TeamError
from second_self.team.application.under_way import UnderWay
from second_self.team.domain.models.group import Group
from second_self.team.domain.models.happening import Happening
from second_self.team.domain.models.happening_kind import HappeningKind
from second_self.team.domain.models.rule import Rule
from second_self.team.domain.ports.group_repository import GroupRepository
from second_self.team.domain.ports.log import Log


class ChangeRules:
    """How the agent answers the group, and how much of the developer's plan that may take."""

    def __init__(self, group: GroupRepository, log: Log, under_way: UnderWay, clock: Callable[[], float]) -> None:
        self._group = group
        self._log = log
        self._under_way = under_way
        self._clock = clock

    def execute(self, rule: str) -> None:
        group = self._load()
        if rule not in set(Rule):
            raise TeamError(f"There is no rule called {rule}.")
        self._change(replace(group, rule=Rule(rule)), rule)
        if rule == Rule.OFF:
            self._under_way.stop_all()

    def limit(self, a_day: int, longest: int) -> None:
        group = self._load()
        if not 1 <= a_day <= 500 or not 30 <= longest <= 600:
            raise TeamError("Between 1 and 500 questions a day, and between 30 and 600 seconds for one answer.")
        self._change(replace(group, a_day=a_day, longest=longest), f"{a_day} a day, {longest} seconds")

    def _load(self) -> Group:
        group = self._group.load()
        if group is None:
            raise TeamError("You are not in a group.")
        return group

    def _change(self, group: Group, detail: str) -> None:
        self._group.save(group)
        self._log.note(Happening(self._clock(), HappeningKind.RULE, detail=detail))
