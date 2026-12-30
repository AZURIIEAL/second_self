import secrets
from collections.abc import Callable
from typing import Final

from second_self.memory.application.dto.project_memory import ProjectMemory
from second_self.memory.application.use_cases.remember_project import RememberProject
from second_self.team.application.dto.asked import Asked
from second_self.team.application.dto.told import Told
from second_self.team.application.effort import Effort
from second_self.team.application.errors import TeamError
from second_self.team.application.memory_text import memory_text
from second_self.team.application.refusals import told
from second_self.team.application.shared_projects import SharedProjects
from second_self.team.application.summaries import REMEMBERED, told_about
from second_self.team.application.under_way import UnderWay
from second_self.team.domain.models.answer import Answer
from second_self.team.domain.models.direction import Direction
from second_self.team.domain.models.group import Group
from second_self.team.domain.models.ids import MemberId, QuestionId
from second_self.team.domain.models.member import Member
from second_self.team.domain.models.question import Question
from second_self.team.domain.models.refusal import Refusal
from second_self.team.domain.models.rule import Rule
from second_self.team.domain.models.step import Step
from second_self.team.domain.models.task import Task
from second_self.team.domain.ports.answerer import Answerer
from second_self.team.domain.ports.group_repository import GroupRepository
from second_self.team.domain.ports.log import Log
from second_self.team.domain.ports.member_repository import MemberRepository
from second_self.team.domain.ports.scratch import Scratch
from second_self.team.domain.services.calling_names import plain_name
from second_self.team.domain.services.project_names import find_project, names_of
from second_self.work.application.errors import NoSuchBranch, WorkError
from second_self.work.application.use_cases.copy_project import CopyProject

_DAY: Final = 86400.0
_LONGEST: Final = 6000  # letters of a question
_AROUND: Final = 60  # seconds for reading the memory and copying the code


class AnswerQuestion:
    """Answer somebody else's agent, from the memory and the code of one open project.

    Everything that could tell too much is decided here and not by the agent that writes the answer:
    it gets the memory of this one project and a copy of its code, and can reach nothing else.
    """

    def __init__(
        self,
        group: GroupRepository,
        members: MemberRepository,
        projects: SharedProjects,
        log: Log,
        under_way: UnderWay,
        remember: RememberProject,
        copy: CopyProject,
        scratch: Scratch,
        answerer: Answerer,
        clean: Callable[[str], tuple[str, int]],
        clock: Callable[[], float],
    ) -> None:
        """`clean` takes passwords and keys out of a text, and counts them."""
        self._group = group
        self._members = members
        self._projects = projects
        self._log = log
        self._under_way = under_way
        self._remember = remember
        self._copy = copy
        self._scratch = scratch
        self._answerer = answerer
        self._clean = clean
        self._clock = clock

    def patience(self) -> int:
        """Seconds after which nobody has to wait for an answer any more."""
        group = self._group.load()
        return (group.longest if group else 0) + _AROUND

    def execute(self, member: str, asked: Asked) -> Told:
        group, person = self._group.load(), self._members.find(MemberId(member))
        if group is None or person is None:
            raise TeamError("You are not in this group.")
        now = self._clock()
        question = Question(
            id=QuestionId(secrets.token_hex(8)),
            at=now,
            direction=Direction.IN,
            member=person.id,
            person=person.name,
            project=find_project(asked.project, self._projects.all()) or plain_name(asked.project, 80),
            text=self._clean(asked.question[:_LONGEST])[0],
            branch=plain_name(asked.branch, 200),
            theirs=plain_name(asked.id),
        )
        project = find_project(asked.project, self._projects.open())
        why = self._refusal(group, person, project, question.project, now)
        effort = self._under_way.begin(question.id, person.id, project) if project and not why else None
        if project and effort:
            self._work(question, group, project, names_of(self._projects.open()), effort)
        else:
            names = names_of(self._projects.open()) if why in (Refusal.LOCKED, Refusal.UNKNOWN) else {}
            question.refuse(why or Refusal.BUSY, told(why or Refusal.BUSY, group, plain_name(asked.project, 80), list(names)))
            self._log.keep(question)
        return told_about(question)

    def _refusal(self, group: Group, person: Member, project: str | None, named: str, now: float) -> Refusal | None:
        if not person.let_in:
            return Refusal.NOT_LET_IN
        if group.rule is Rule.OFF:
            return Refusal.NOBODY
        if project is None:
            return Refusal.UNKNOWN if self._projects.access().allows(named) else Refusal.LOCKED
        if self._log.answered_since(person.id, now - _DAY) >= group.a_day:
            return Refusal.LIMIT
        return None

    def _work(self, question: Question, group: Group, project: str, names: dict[str, str], effort: Effort) -> None:
        question.project = project
        name = next((name for name, path in names.items() if path == project), "")
        try:
            self._look(question, Step("Looking in your memory"))
            answer, problem = self._find_out(question, group, project, name, effort)
            # What the developer decided meanwhile counts, also for an answer that is ready.
            rule = self._rule_now(question, project)
            if effort.is_stopped or rule is Rule.OFF:
                question.stop()
            elif answer is None:
                question.fail(problem)
            else:
                question.settle(answer, self._clock(), first_ask_me=rule is Rule.ASK)
                question.answer, question.held = self._clean(question.answer)
        except NoSuchBranch:
            question.refuse(Refusal.NO_BRANCH, told(Refusal.NO_BRANCH, group, name, ()))
        except WorkError as error:
            question.fail(str(error))
        except Exception:
            question.fail("Something went wrong here.")
            raise
        finally:
            try:
                self._log.keep(question)
            finally:
                self._under_way.end(question.id)

    def _find_out(
        self, question: Question, group: Group, project: str, name: str, effort: Effort
    ) -> tuple[Answer | None, str]:
        locked = self._projects.access().locked
        memory = self._remember.execute(question.text, project, locked)
        question.thread = memory.found[0].work.id if memory.found else None  # until it says what it used
        folder = self._scratch.make()
        try:
            version = self._copy.execute(project, folder, question.branch or None, locked)
            task = Task(
                question=question.text,
                asked_by=question.person,
                developer=group.me,
                project=name,
                folder=folder,
                version=version or "",
                memory=memory_text(memory),
                longest=group.longest,
            )
            if effort.is_stopped:
                return None, ""
            reading = self._answerer.begin(task)
            effort.attach(reading)
            for step in reading.steps():
                self._look(question, step)
            answer = reading.answer()
        finally:
            self._scratch.clear(folder)
        if version:
            question.look(Step("", f"The code of {version}"))
        return (_with_known_work(answer, memory, question), "") if answer else (None, reading.problem)

    def _look(self, question: Question, step: Step) -> None:
        question.look(step)
        self._log.keep(question)

    def _rule_now(self, question: Question, project: str) -> Rule:
        """A lock, a goodbye or leaving the group means that there is no answer any more."""
        group, person = self._group.load(), self._members.find(question.member)
        wanted = person is not None and person.let_in and self._projects.access().allows(project)
        return group.rule if group and wanted else Rule.OFF


def _with_known_work(answer: Answer, memory: ProjectMemory, question: Question) -> Answer:
    """Only work it was really given counts as what it relied on."""
    given = {found.work.id: found.work.name for found in memory.found} | {latest.work.id: latest.work.name for latest in memory.latest}
    used = tuple(id for id in dict.fromkeys(answer.used) if id in given)
    for id in used:
        question.look(Step("", f"{REMEMBERED}{given[id][:120]}"))
    return Answer(answer.text, answer.known, used, answer.tokens)
