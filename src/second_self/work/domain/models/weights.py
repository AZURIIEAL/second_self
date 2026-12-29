from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Weights:
    """How far each clue is trusted. Fitted to real history by `evaluation`, not chosen by hand."""

    same_session: float = 0.82  # the thread this session was just on
    pause: float = 0.51  # how much of that trust a long break takes away
    seen_in_session: float = 0.19  # a thread this session was on earlier
    fresh: float = 0.16  # touched by the last few turns, in any session
    files: float = 0.92
    words: float = 1.39
    reply: float = 1.43  # how the agent described the work
    new: float = 0.95  # how convincing a thread must be for a turn to join it
    new_session: float = -0.3  # added to `new` for the first turn of a session
    substance: float = 0.4  # added to `new` for a long message, which could open new work
    memory: float = 0.8  # how much of a thread's description survives each new turn
    brevity: float = 1.07  # how much a short message ("continue", "push it") lowers `new`
