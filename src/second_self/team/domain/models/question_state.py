from enum import StrEnum


class QuestionState(StrEnum):
    WORKING = "working"
    ANSWERED = "answered"
    UNSURE = "unsure"  # the agent did not find it, so it is up to the developer
    PREPARED = "prepared"  # there is an answer, and the developer decides whether it goes out
    WAITING = "waiting"  # the developer on the other side still has to look at it
    REFUSED = "refused"
    STOPPED = "stopped"
    FAILED = "failed"
