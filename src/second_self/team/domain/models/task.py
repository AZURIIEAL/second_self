from dataclasses import dataclass


@dataclass(frozen=True, slots=True, kw_only=True)
class Task:
    """All that the answering agent gets."""

    question: str
    asked_by: str
    developer: str  # whose agent it is
    project: str  # its name
    folder: str  # a copy of the code, or an empty folder
    version: str  # empty when there is no code
    memory: str  # what is remembered about this project
    longest: int  # seconds
