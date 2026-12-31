from collections.abc import Callable, Mapping
from dataclasses import replace
from functools import cache
from hashlib import sha256
from typing import Final, NamedTuple

from second_self.memory.application.finding import find_work
from second_self.team.application.dto.agent_seen import AgentSeen
from second_self.team.application.dto.chat_seen import ChatSeen
from second_self.team.application.dto.decision_seen import DecisionSeen
from second_self.team.application.dto.file_seen import FileSeen
from second_self.team.application.dto.map_seen import MapSeen
from second_self.team.application.dto.matches_seen import MatchesSeen
from second_self.team.application.dto.message_seen import MessageSeen
from second_self.team.application.dto.sight_seen import SightSeen
from second_self.team.application.dto.tie_seen import TieSeen
from second_self.team.application.dto.work_seen import WorkSeen
from second_self.team.application.errors import TeamError
from second_self.team.application.shared_projects import SharedProjects
from second_self.team.domain.services.project_names import place_of
from second_self.work.application.dto.agent_at_work import AgentAtWork
from second_self.work.application.dto.exchange import Exchange
from second_self.work.application.dto.part_of_work import PartOfWork
from second_self.work.application.dto.thread_detail import ThreadDetail
from second_self.work.application.dto.tied_work import TiedWork
from second_self.work.application.use_cases.read_part import ReadPart
from second_self.work.application.use_cases.see_agents import SeeAgents
from second_self.work.application.use_cases.sync_history import SyncHistory

_FOUND: Final = 30  # pieces of work
_WORDS: Final = 300  # letters to look for
_NAME: Final = 300  # letters of a name: some work is called like the whole message it began with
_TO_OTHERS: Final = {"Writing to you": "Writing an answer", "Asking you a question": "Asking a question"}


class _View(NamedTuple):
    """What there is to tell right now, and how."""

    named: Mapping[str, str]  # what each open project is called -> where it is
    part: PartOfWork
    told: Callable[[str], str]  # a text without what is nobody's business
    place: Callable[[str], str]  # a file as others know it


class OpenWork:
    """The work of the developer as somebody else may see it.

    What could tell too much is decided here, in one place: nothing of a locked project, nothing that
    touched one, no folder of this computer, and no word of what was said while chats are not shared.
    """

    def __init__(
        self,
        projects: SharedProjects,
        sync: SyncHistory,
        part: ReadPart,
        agents: SeeAgents,
        discreet: Callable[[str, frozenset[str]], str],
    ) -> None:
        """`discreet` takes out of a text who the developer is, and where the folders are that are passed with it."""
        self._projects = projects
        self._sync = sync
        self._part = part
        self._agents = agents
        self._discreet = discreet

    def sight(self, chats: bool, known: str = "") -> SightSeen:
        """`known` is the mark of the map they have already."""
        view = self._read()
        works = tuple(_work(detail, view) for detail in view.part.details)
        ties, files = _tied(view.part.tied, view.place)
        written = [[len(exchange.outcome) for exchange in detail.exchanges] for detail in view.part.details]  # an answer can grow
        mark = sha256(repr((works, ties, files, written)).encode()).hexdigest()[:16]
        return SightSeen(chats, self._running(view, chats), None if mark == known else MapSeen(mark, works, ties, files))

    def chat(self, work: str) -> ChatSeen:
        view = self._read()
        detail = next((detail for detail in view.part.details if detail.thread.id == work), None)
        if detail is None:  # it sounds the same whether it is locked or does not exist
            raise TeamError("There is no such chat here.")
        return ChatSeen(_work(detail, view), tuple(_message(exchange, view) for exchange in detail.exchanges))

    def search(self, words: str) -> MatchesSeen:
        view = self._read()
        as_told = [_as_told(detail, view.told) for detail in view.part.details]  # or it would find what is left out of them
        found = find_work(words[:_WORDS], as_told, limit=_FOUND, asked=0, outcome=0, excerpts=1)
        return MatchesSeen(tuple(one.work.id for one in found))

    def _read(self) -> _View:
        self._sync.execute()  # first what is new: it can say that something touched a locked project
        named, locked = self._projects.named(), self._projects.access().locked

        def told(text: str) -> str:
            return self._discreet(text, locked)

        @cache  # one file can tie a lot of work together
        def place(path: str) -> str:
            return told(place_of(path, named))

        return _View(named, self._part.execute(list(named.values()), locked), told, place)

    def _running(self, view: _View, chats: bool) -> tuple[AgentSeen, ...]:
        names = {project: name for name, project in view.named.items()}
        details = {detail.thread.id: detail for detail in view.part.details}
        return tuple(
            _agent(agent, names[agent.project], details.get(agent.thread or ""), view, chats)
            for agent in self._agents.execute()
            if agent.project in names
        )


def _agent(agent: AgentAtWork, project: str, detail: ThreadDetail | None, view: _View, chats: bool) -> AgentSeen:
    """What it is on is only told when the message it works on is told as well."""
    on_show = detail and any(e.session == agent.session and e.asked == agent.asked for e in detail.exchanges)
    if detail is None or not on_show:
        return AgentSeen(project=project, working=agent.working, since=agent.since, work=None, work_name="")
    return AgentSeen(
        project=project,
        working=agent.working,
        since=agent.since,
        work=detail.thread.id,
        work_name=view.told(detail.thread.name)[:_NAME],
        asked=view.told(agent.asked) if chats else "",
        doing=view.told(_TO_OTHERS.get(agent.doing, agent.doing)) if chats else "",
        helpers=tuple(map(view.told, agent.helpers)) if chats else (),
    )


def _work(detail: ThreadDetail, view: _View) -> WorkSeen:
    thread = detail.thread
    return WorkSeen(
        id=thread.id,
        name=view.told(thread.name)[:_NAME],
        project=next(name for name, project in view.named.items() if project == thread.project),
        layer=thread.layer,
        messages=thread.messages,
        last_at=thread.last_at,
        quiet_for=thread.quiet_for,
        unfinished=thread.unfinished,
    )


def _as_told(detail: ThreadDetail, told: Callable[[str], str]) -> ThreadDetail:
    said = (
        replace(
            exchange, asked=told(exchange.asked), outcome=told(exchange.outcome),
            decisions=tuple(replace(d, question=told(d.question), picked=told(d.picked)) for d in exchange.decisions),
        )
        for exchange in detail.exchanges
    )  # fmt: skip
    return ThreadDetail(replace(detail.thread, name=told(detail.thread.name)), tuple(said))


def _message(exchange: Exchange, view: _View) -> MessageSeen:
    return MessageSeen(
        id=exchange.id,
        at=exchange.at,
        asked=view.told(exchange.asked),
        outcome=view.told(exchange.outcome),
        changed=tuple(map(view.place, exchange.changed)),
        decisions=tuple(
            DecisionSeen(view.told(d.question), view.told(d.picked), tuple(map(view.told, d.turned_down)))
            for d in exchange.decisions
        ),
    )


def _tied(tied: TiedWork, place: Callable[[str], str]) -> tuple[tuple[TieSeen, ...], tuple[FileSeen, ...]]:
    """Files outside of every project can have the same name, and are then one file for others."""
    ties = tuple(
        TieSeen(tie.one, tie.other, round(tie.strength, 3), tuple(dict.fromkeys(map(place, tie.files))))
        for tie in tied.ties
    )
    users: dict[str, dict[str, None]] = {}
    for file in tied.files:
        users.setdefault(place(file.path), {}).update(dict.fromkeys(file.threads))
    return ties, tuple(FileSeen(path, tuple(works)) for path, works in users.items())
