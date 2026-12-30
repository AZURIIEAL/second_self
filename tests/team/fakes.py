"""An answering agent that does only what a test tells it to."""

import os
from collections.abc import Iterator, Sequence
from threading import Event

from second_self.team.domain.models.answer import Answer
from second_self.team.domain.models.step import Step
from second_self.team.domain.models.task import Task
from second_self.team.domain.ports.answerer import Answerer
from second_self.team.domain.ports.reading import Reading


class FakeReading(Reading):
    def __init__(self, steps: Sequence[Step], answer: Answer | None, wait: bool) -> None:
        self._steps = steps
        self._answer = answer
        self.go_on = Event()
        self.begun = Event()
        self.stopped = False
        if not wait:
            self.go_on.set()

    def steps(self) -> Iterator[Step]:
        yield from self._steps
        self.begun.set()
        self.go_on.wait(10)

    def answer(self) -> Answer | None:
        return None if self.stopped else self._answer

    @property
    def problem(self) -> str:
        return "It took too long."

    def stop(self) -> None:
        self.stopped = True
        self.go_on.set()


class FakeAnswerer(Answerer):
    def __init__(self) -> None:
        self.tasks: list[Task] = []
        self.files: list[list[str]] = []  # what was in the folder of each task
        self.readings: list[FakeReading] = []
        self.steps: Sequence[Step] = (Step("Reading login.py"), Step("Reading login.py", "login.py"))
        self.answer: Answer | None = Answer("Use `login()`.", known=True, used=(), tokens=900)
        self.wait = False
        self.asked = Event()

    def begin(self, task: Task) -> Reading:
        self.tasks.append(task)
        self.files.append(sorted(name for _, _, names in os.walk(task.folder) for name in names))
        self.readings.append(FakeReading(self.steps, self.answer, self.wait))
        self.asked.set()
        return self.readings[-1]
