from dataclasses import dataclass

from second_self.work.domain.models.changed_file import ChangedFile


@dataclass(frozen=True, slots=True)
class WorkingTree:
    """The files of a project as they are on the disk right now, compared with git."""

    changed: tuple[ChangedFile, ...] = ()

    @property
    def is_clean(self) -> bool:
        return not self.changed

    def changed_since(self, moment: float) -> bool:
        """Some changes were lying there before anyone worked on it, and are nobody's loose end."""
        return any(file.at is not None and file.at > moment for file in self.changed)
