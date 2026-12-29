from dataclasses import dataclass

from second_self.work.domain.models.activity import Activity


@dataclass(kw_only=True)
class Project(Activity):
    """Everything done in one project, as if it were one long thread."""

    path: str
