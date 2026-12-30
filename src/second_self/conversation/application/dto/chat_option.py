from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ChatOption:
    label: str
    about: str
