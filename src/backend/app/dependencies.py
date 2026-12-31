from datetime import UTC, datetime, timedelta
from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.authentication import Authenticator
from app.config import get_settings
from app.database import get_db
from app.stores import SqlAccountStore, SqlSessionStore

# "function" ends the transaction before the answer is sent. Without it, the API could confirm
# an operation and then fail to save it (NFR-12)
Db = Annotated[Session, Depends(get_db, scope="function")]


def get_authenticator(db: Db) -> Authenticator:
    lifetime = timedelta(minutes=get_settings().session_minutes)
    return Authenticator(SqlAccountStore(db), SqlSessionStore(db), lambda: datetime.now(UTC), lifetime)


Auth = Annotated[Authenticator, Depends(get_authenticator)]
