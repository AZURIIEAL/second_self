import json
from typing import NamedTuple, Self

from second_self.work.domain.models.choice import Choice
from second_self.work.domain.models.ids import SessionId, TurnId
from second_self.work.domain.models.involvement import EDITED
from second_self.work.domain.models.turn import Turn


class TurnRow(NamedTuple):
    """A turn the way the database keeps it. The order is that of the table."""

    id: str
    session: str
    at: float
    project: str
    branch: str
    text: str
    files: str
    commits: int
    merged: int
    tests_failing: int | None
    reply: str
    title: str
    outcome: str
    changed: str | None  # None: from before this was kept
    only_memory: int
    choices: str
    until: float | None

    @classmethod
    def from_turn(cls, turn: Turn) -> Self:
        return cls(
            turn.id, turn.session, turn.at, turn.project, turn.branch, turn.text, json.dumps(dict(turn.files)),
            turn.commits, turn.merged, turn.tests_failing, turn.reply, turn.title,
            turn.outcome, json.dumps(turn.changed), turn.only_memory,
            json.dumps([[choice.question, choice.options, choice.picked] for choice in turn.choices]), turn.until,
        )  # fmt: skip

    def to_turn(self) -> Turn:
        files: dict[str, float] = json.loads(self.files)
        edited = [path for path, involvement in files.items() if involvement >= EDITED]
        changed: list[str] = json.loads(self.changed) if self.changed is not None else edited
        choices: list[tuple[str, list[str], str]] = json.loads(self.choices)
        return Turn(
            id=TurnId(self.id),
            session=SessionId(self.session),
            at=self.at,
            project=self.project,
            branch=self.branch,
            text=self.text,
            files=files,
            commits=self.commits,
            merged=bool(self.merged),
            tests_failing=None if self.tests_failing is None else bool(self.tests_failing),
            reply=self.reply,
            title=self.title,
            outcome=self.outcome,
            changed=tuple(changed),
            only_memory=bool(self.only_memory),
            choices=tuple(Choice(question, tuple(options), picked) for question, options, picked in choices),
            until=self.until,
        )
