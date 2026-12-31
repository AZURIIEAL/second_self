from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class FileSeen:
    path: str  # begins with the name of the project
    works: tuple[str, ...]
