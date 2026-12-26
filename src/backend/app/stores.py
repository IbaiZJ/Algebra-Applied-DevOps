from datetime import datetime

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.models import LoginSession, StaffAccount


class SqlAccountStore:
    def __init__(self, db: Session) -> None:
        self._db = db

    def find_by_username(self, username: str) -> StaffAccount | None:
        return self._db.scalar(select(StaffAccount).where(StaffAccount.username == username))


class SqlSessionStore:
    def __init__(self, db: Session) -> None:
        self._db = db

    def add(self, account: StaffAccount, token_hash: str, expires_at: datetime) -> None:
        self._db.add(LoginSession(account=account, token_hash=token_hash, expires_at=expires_at))

    def find(self, token_hash: str) -> tuple[StaffAccount, datetime] | None:
        row = self._db.execute(
            select(StaffAccount, LoginSession.expires_at)
            .join(LoginSession, LoginSession.account_id == StaffAccount.id)
            .where(LoginSession.token_hash == token_hash)
        ).first()
        return (row[0], row[1]) if row else None

    def delete(self, token_hash: str) -> None:
        self._db.execute(delete(LoginSession).where(LoginSession.token_hash == token_hash))
