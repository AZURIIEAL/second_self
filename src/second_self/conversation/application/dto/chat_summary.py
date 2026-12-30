from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ChatSummary:
    id: str
    name: str
    folder: str
    mode: str  # auto, ask or plan
    state: str  # idle, working or waiting
    session: str | None
    last_at: float  # seconds since 1970
