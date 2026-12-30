from dataclasses import dataclass, replace
from typing import Self

from second_self.conversation.domain.models.diff import Diff
from second_self.conversation.domain.models.ids import StepId
from second_self.conversation.domain.models.step_state import StepState


@dataclass(frozen=True, slots=True)
class Step:
    """One thing the assistant did, such as reading a file or running a command."""

    id: StepId
    title: str
    detail: str = ""  # the whole command or path
    diff: Diff | None = None
    output: str = ""
    state: StepState = StepState.RUNNING

    def ended(self, output: str, failed: bool) -> Self:
        return replace(self, output=output, state=StepState.FAILED if failed else StepState.DONE)

    def stopped(self) -> Self:
        return replace(self, state=StepState.STOPPED) if self.state is StepState.RUNNING else self
