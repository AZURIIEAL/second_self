from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class InvitationView:
    code: str
    until: float
    address: str
