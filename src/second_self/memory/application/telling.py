"""Decide how much of a piece of work is told, so that it helps an agent without burying it."""

from collections.abc import Sequence

from second_self.memory.application.dto.excerpt import Excerpt
from second_self.memory.application.dto.work_in_brief import WorkInBrief
from second_self.memory.application.dto.work_in_detail import WorkInDetail
from second_self.memory.domain.services.shortening import shorten
from second_self.work.application.dto.decision import Decision
from second_self.work.application.dto.exchange import Exchange
from second_self.work.application.dto.thread_detail import ThreadDetail
from second_self.work.application.dto.thread_summary import ThreadSummary


def in_brief(thread: ThreadSummary) -> WorkInBrief:
    return WorkInBrief(
        thread.id, thread.name, thread.project, thread.layer, thread.last_at, thread.messages, thread.unfinished
    )


def excerpt(exchange: Exchange, asked: int, outcome: int) -> Excerpt:
    """`asked` and `outcome` are the characters there is room for."""
    told = shorten(exchange.outcome, outcome) if outcome else ""
    return Excerpt(
        exchange.id, exchange.at, shorten(exchange.asked, asked), told, tuple(map(_decided, exchange.decisions))
    )


def _decided(decision: Decision) -> str:
    instead = f" (instead of: {' | '.join(decision.turned_down)})" if decision.turned_down else ""
    return f"{shorten(' '.join(decision.question.split()), 200)} → {decision.picked}{instead}"


def latest(detail: ThreadDetail, count: int, asked: int, outcome: int) -> WorkInDetail:
    """How it began, and the last few messages."""
    exchanges = [exchange for exchange in detail.exchanges if exchange.is_work]
    shown = exchanges[-count:]
    excerpts = [excerpt(exchange, asked, outcome) for exchange in shown]
    if len(exchanges) > count:
        excerpts.insert(0, excerpt(exchanges[0], asked, 0))
    return WorkInDetail(in_brief(detail.thread), tuple(excerpts), len(exchanges) - len(excerpts), edited(exchanges, 6))


def edited(exchanges: Sequence[Exchange], count: int) -> tuple[str, ...]:
    """The files changed last, each once."""
    paths = (path for exchange in reversed(exchanges) for path in reversed(exchange.changed))
    return tuple(dict.fromkeys(paths))[:count]
