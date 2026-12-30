"""What the page can ask for, and what it can change."""

from collections.abc import Callable, Mapping

from second_self.character.application.character_actions import CharacterActions
from second_self.interfaces.arguments import required_text
from second_self.interfaces.web.given import Given, yes_or_no
from second_self.memory.application.memory_actions import MemoryActions
from second_self.work.application.errors import NothingRemembered
from second_self.work.application.work_actions import WorkActions


class Api:
    """Every answer is a DTO, or a mapping or list of them."""

    def __init__(self, work: WorkActions, memory: MemoryActions, character: CharacterActions) -> None:
        self._work = work
        self._memory = memory
        self._character = character
        self.questions: Mapping[str, Callable[[Given], object]] = {
            "agents": lambda given: work.see_agents.execute(),
            "work": self._all_work,
            "ties": lambda given: work.see_ties.execute(),
            "sessions": lambda given: work.see_sessions.execute(),
            "open": lambda given: {"ends": work.see_open.execute(), "own_commits": work.see_own_commits.execute()},
            "thread": lambda given: work.show.execute(required_text(given, "id")),
            "search": lambda given: memory.search.execute(required_text(given, "question")),
            "developer": lambda given: character.know.execute(only_earned=False),
        }
        self.changes: Mapping[str, Callable[[Given], object]] = {
            "pin": self._pin,
            "settle": lambda given: work.settle.execute(required_text(given, "id"), yes_or_no(given, "settled")),
            "finish": lambda given: work.finish.execute(required_text(given, "id")),
            "rename": lambda given: work.rename.execute(required_text(given, "id"), required_text(given, "name")),
            "agree": lambda given: character.confirm.execute(required_text(given, "id")),
            "reject": lambda given: character.reject.execute(required_text(given, "id")),
            "correct": lambda given: character.correct.execute(
                required_text(given, "id"), required_text(given, "statement")
            ),
        }

    def _all_work(self, given: Given) -> object:
        self._work.catch_up.execute()
        try:
            return {
                "current": self._work.see_current.execute().current.id,
                "threads": self._work.list_threads.execute(with_archive=True),
            }
        except NothingRemembered:
            return {"current": None, "threads": []}

    def _pin(self, given: Given) -> object:
        self._work.pin.execute(required_text(given, "id"), pinned=yes_or_no(given, "pinned"))
        return None

