from enum import Enum


class Verdict(Enum):
    """What became of a request."""

    OPEN = "open"
    ALLOWED = "allowed"
    REFUSED = "refused"
    WITHDRAWN = "withdrawn"  # it was stopped before anybody decided
