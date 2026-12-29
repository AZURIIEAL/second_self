from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Evidence:
    """Something the developer said that shows a trait, in their own words."""

    message: str  # the id of the message it was said in
    session: str
    at: float
    quote: str
