from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Version:
    """A project as it was committed at one moment."""

    project: str
    branch: str
    commit: str

    def __str__(self) -> str:
        return f"{self.branch} at {self.commit[:7]}"
