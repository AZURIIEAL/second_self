import sqlite3

from second_self.team.domain.models.invitation import Invitation
from second_self.team.domain.ports.invitation_repository import InvitationRepository


class SqliteInvitationRepository(InvitationRepository):
    def __init__(self, connection: sqlite3.Connection) -> None:
        self._db = connection

    def current(self) -> Invitation | None:
        for address, port, secret, until in self._db.execute("SELECT address, port, secret, until FROM invitation"):
            return Invitation(address, port, secret, until)
        return None

    def save(self, invitation: Invitation) -> None:
        with self._db:
            self._db.execute("DELETE FROM invitation")
            self._db.execute(
                "INSERT INTO invitation (address, port, secret, until) VALUES (?, ?, ?, ?)",
                (invitation.address, invitation.port, invitation.secret, invitation.until),
            )

    def take(self) -> bool:
        with self._db:
            return self._db.execute("DELETE FROM invitation").rowcount > 0
