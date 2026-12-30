from enum import StrEnum


class Refusal(StrEnum):
    """Why a question was not answered."""

    LOCKED = "locked"
    UNKNOWN = "unknown"  # there is no such project
    NO_BRANCH = "no branch"
    NOBODY = "nobody"  # the developer lets nobody be answered for now
    LIMIT = "limit"
    BUSY = "busy"
    NOT_LET_IN = "not let in"
    DECLINED = "declined"  # the developer looked at it and said no
