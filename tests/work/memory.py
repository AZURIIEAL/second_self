"""The ports of the domain, kept in memory instead of on disk."""

from collections.abc import Iterable, Mapping, Sequence

from second_self.work.domain.models.commit import Commit
from second_self.work.domain.models.ids import ThreadId, TurnId
from second_self.work.domain.models.mark import Mark
from second_self.work.domain.models.revisit import Revisit
from second_self.work.domain.models.running_agent import RunningAgent
from second_self.work.domain.models.save_point import SavePoint
from second_self.work.domain.models.turn import Turn
from second_self.work.domain.models.working_tree import WorkingTree
from second_self.work.domain.ports.agent_watcher import AgentWatcher
from second_self.work.domain.ports.commit_log import CommitLog
from second_self.work.domain.ports.correction_repository import CorrectionRepository
from second_self.work.domain.ports.history_source import HistorySource
from second_self.work.domain.ports.mark_repository import MarkRepository
from second_self.work.domain.ports.project_move_repository import ProjectMoveRepository
from second_self.work.domain.ports.revisit_repository import RevisitRepository
from second_self.work.domain.ports.save_point_repository import SavePointRepository
from second_self.work.domain.ports.settled_repository import SettledRepository
from second_self.work.domain.ports.turn_repository import TurnRepository
from second_self.work.domain.ports.working_trees import WorkingTrees


class FixedHistory(HistorySource):
    def __init__(self, turns: Sequence[Turn]) -> None:
        self._turns = turns
        self.confirmed = False

    def read(self) -> list[Turn]:
        return list(self._turns)

    def confirm(self) -> None:
        self.confirmed = True


class MemoryTurns(TurnRepository):
    def __init__(self, turns: Sequence[Turn] = ()) -> None:
        self._turns = {turn.id: turn for turn in turns}

    def save(self, turns: Sequence[Turn]) -> int:
        before = len(self._turns)
        self._turns.update({turn.id: turn for turn in turns})
        return len(self._turns) - before

    def all(self) -> list[Turn]:
        return sorted(self._turns.values(), key=lambda turn: (turn.at, turn.id))


class MemoryCorrections(CorrectionRepository):
    def __init__(self) -> None:
        self._threads: dict[TurnId, ThreadId] = {}

    def save(self, turns: Sequence[TurnId], thread: ThreadId, at: float) -> None:
        self._threads.update(dict.fromkeys(turns, thread))

    def all(self) -> dict[TurnId, ThreadId]:
        return dict(self._threads)


class MemoryMarks(MarkRepository):
    def __init__(self) -> None:
        self._marks: dict[ThreadId, Mark] = {}

    def save(self, thread: ThreadId, mark: Mark) -> None:
        self._marks[thread] = mark

    def all(self) -> dict[ThreadId, Mark]:
        return dict(self._marks)


class MemoryMoves(ProjectMoveRepository):
    def __init__(self) -> None:
        self._moves: dict[str, str] = {}

    def save(self, old: str, new: str) -> None:
        self._moves[old] = new

    def all(self) -> dict[str, str]:
        return dict(self._moves)


class FixedAgents(AgentWatcher):
    def __init__(self, *agents: RunningAgent) -> None:
        self._agents = agents

    def running(self) -> list[RunningAgent]:
        return list(self._agents)


class FixedTrees(WorkingTrees):
    def __init__(self, trees: Mapping[str, WorkingTree]) -> None:
        self._trees = trees

    def look(self, projects: Iterable[str]) -> dict[str, WorkingTree]:
        return {project: self._trees[project] for project in projects if project in self._trees}


class FixedCommits(CommitLog):
    def __init__(self, commits: Mapping[str, list[Commit]]) -> None:
        self._commits = commits
        self.asked: dict[str, float] = {}

    def since(self, moments: Mapping[str, float]) -> dict[str, list[Commit]]:
        self.asked |= moments
        return {project: self._commits.get(project, []) for project in moments}


class MemorySavePoints(SavePointRepository):
    def __init__(self) -> None:
        self._points: list[SavePoint] = []

    def save(self, point: SavePoint) -> None:
        self._points.append(point)

    def all(self) -> list[SavePoint]:
        return list(self._points)


class MemorySettled(SettledRepository):
    def __init__(self) -> None:
        self._messages: set[TurnId] = set()

    def save(self, message: TurnId, settled: bool) -> None:
        (self._messages.add if settled else self._messages.discard)(message)

    def all(self) -> set[TurnId]:
        return set(self._messages)


class MemoryRevisits(RevisitRepository):
    def __init__(self) -> None:
        self._revisits: list[Revisit] = []

    def save(self, revisit: Revisit) -> None:
        self._revisits.append(revisit)

    def all(self) -> list[Revisit]:
        return list(self._revisits)
