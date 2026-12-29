from collections.abc import Mapping
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Request:
    """One message from an agent."""

    id: str | int | None  # None: a notification, which gets no answer
    method: str
    params: Mapping[str, object]
    version: str | None  # the protocol version it speaks; older agents say it only once, at the start
