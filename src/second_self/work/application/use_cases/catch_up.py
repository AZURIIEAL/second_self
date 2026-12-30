from second_self.work.application.use_cases.notice_saves import NoticeSaves
from second_self.work.application.use_cases.sync_history import SyncHistory


class CatchUp:
    """Bring the memory up to date, before telling anyone what is going on."""

    def __init__(self, sync: SyncHistory, notice: NoticeSaves) -> None:
        self._sync = sync
        self._notice = notice

    def execute(self) -> int:
        """Returns how many messages were new."""
        new = self._sync.execute()
        self._notice.execute()
        return new
