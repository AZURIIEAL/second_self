"""Turn what another computer shows of its work into models. What makes no sense is left out or cut to size."""

import math
import re
from typing import Final

from second_self.team.domain.models.shown_agent import ShownAgent
from second_self.team.domain.models.shown_chat import ShownChat
from second_self.team.domain.models.shown_decision import ShownDecision
from second_self.team.domain.models.shown_file import ShownFile
from second_self.team.domain.models.shown_map import ShownMap
from second_self.team.domain.models.shown_message import ShownMessage
from second_self.team.domain.models.shown_tie import ShownTie
from second_self.team.domain.models.shown_work import ShownWork
from second_self.team.domain.models.sight import Sight
from second_self.team.domain.services.calling_names import plain_name
from second_self.team.infrastructure.raw import Raw, items, mapping, number, text, texts

_ID: Final = re.compile(r"[\w-]{1,100}")  # it becomes a part of an address on the page
_LAYERS: Final = ("active", "recent", "archive")
_WORKS: Final = 5_000
_TIES: Final = 20_000
_FILES: Final = 20_000
_AGENTS: Final = 50
_MESSAGES: Final = 5_000
_SAID: Final = 1_000_000  # letters of one message
_NAME: Final = 300
_PATH: Final = 500


def sight_in(raw: Raw) -> Sight:
    shown = mapping(raw.get("map"))
    return Sight(
        chats=raw.get("chats") is True,
        agents=tuple(_agent(mapping(agent)) for agent in items(raw.get("agents"))[:_AGENTS]),
        map=_map(shown) if shown else None,
    )


def chat_in(raw: Raw) -> ShownChat:
    messages = tuple(_message(mapping(message)) for message in items(raw.get("messages"))[:_MESSAGES])
    return ShownChat(_work(mapping(raw.get("work"))), messages)


def matches_in(raw: Raw) -> tuple[str, ...]:
    return texts(raw.get("works"))[:_WORKS]


def _map(raw: Raw) -> ShownMap:
    works = tuple(work for item in items(raw.get("works"))[:_WORKS] if _ID.fullmatch((work := _work(mapping(item))).id))
    known = {work.id for work in works}
    ties = (mapping(tie) for tie in items(raw.get("ties"))[:_TIES])
    files = (mapping(file) for file in items(raw.get("files"))[:_FILES])
    return ShownMap(
        mark=text(raw.get("mark"))[:_NAME],
        works=works,
        ties=tuple(tie for item in ties if (tie := _tie(item)).one in known and tie.other in known and tie.files),
        files=tuple(
            ShownFile(_line(file, "path", _PATH), tuple(id for id in texts(file.get("works")) if id in known)) for file in files
        ),
    )


def _work(raw: Raw) -> ShownWork:
    layer = text(raw.get("layer"))
    return ShownWork(
        id=text(raw.get("id")),
        name=_line(raw, "name", _NAME) or "Without a name",
        project=_line(raw, "project", _NAME) or "Without a name",
        layer=layer if layer in _LAYERS else _LAYERS[-1],
        messages=max(0, number(raw.get("messages"))),
        last_at=_amount(raw.get("last_at")),
        quiet_for=max(0, number(raw.get("quiet_for"))),
        unfinished=raw.get("unfinished") is True,
    )


def _tie(raw: Raw) -> ShownTie:
    files = tuple(plain_name(path, _PATH) for path in texts(raw.get("files"))[:_FILES])
    return ShownTie(text(raw.get("one")), text(raw.get("other")), _amount(raw.get("strength")), files)


def _agent(raw: Raw) -> ShownAgent:
    return ShownAgent(
        project=_line(raw, "project", _NAME) or "Without a name",
        working=raw.get("working") is True,
        since=_amount(raw.get("since")),
        work=text(raw.get("work")) or None,
        work_name=_line(raw, "work_name", _NAME),
        asked=text(raw.get("asked"))[:_SAID],
        doing=_line(raw, "doing", _NAME),
        helpers=tuple(plain_name(helper, _NAME) for helper in texts(raw.get("helpers"))[:_AGENTS]),
    )


def _message(raw: Raw) -> ShownMessage:
    return ShownMessage(
        id=text(raw.get("id")),
        at=_amount(raw.get("at")),
        asked=text(raw.get("asked"))[:_SAID],
        outcome=text(raw.get("outcome"))[:_SAID],
        changed=tuple(plain_name(path, _PATH) for path in texts(raw.get("changed"))),
        decisions=tuple(_decision(mapping(decision)) for decision in items(raw.get("decisions"))),
    )


def _decision(raw: Raw) -> ShownDecision:
    return ShownDecision(text(raw.get("question"))[:_SAID], text(raw.get("picked"))[:_SAID], texts(raw.get("turned_down")))


def _line(raw: Raw, name: str, longest: int) -> str:
    return plain_name(text(raw.get(name)), longest)


def _amount(value: object) -> float:
    """A moment or a strength. The page would break on something that is not a real number."""
    if isinstance(value, bool) or not isinstance(value, int | float):
        return 0.0
    try:
        found = float(value)
    except OverflowError:
        return 0.0
    return found if math.isfinite(found) and 0 <= found < 1e11 else 0.0
