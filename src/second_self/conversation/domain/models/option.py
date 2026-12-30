from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Option:
    label: str
    about: str
