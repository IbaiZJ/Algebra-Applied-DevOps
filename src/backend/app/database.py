from collections.abc import Iterator
from functools import lru_cache

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session

from app.config import get_settings


@lru_cache
def get_engine() -> Engine:
    return create_engine(get_settings().database_url.get_secret_value(), pool_pre_ping=True)


def get_db() -> Iterator[Session]:
    """Give each request one transaction: saved if it succeeds, undone if it fails (NFR-12)."""
    with Session(get_engine()) as db, db.begin():
        yield db
