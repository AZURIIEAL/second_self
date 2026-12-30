from second_self.team.application.errors import TeamError
from second_self.team.application.under_way import UnderWay
from second_self.team.domain.models.ids import QuestionId


class StopAnswer:
    """Do not answer this after all."""

    def __init__(self, under_way: UnderWay) -> None:
        self._under_way = under_way

    def execute(self, question: str) -> None:
        if not self._under_way.stop(QuestionId(question)):
            raise TeamError("This is over already.")
