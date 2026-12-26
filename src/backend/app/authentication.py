"""Login rules. They do not depend on HTTP or on the database, so they can be tested on their own."""

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Protocol

from app.models import StaffAccount
from app.passwords import UNKNOWN_ACCOUNT_HASH, verify_password
from app.tokens import hash_token, new_token


class InvalidCredentialsError(Exception):
    """The username or the password is wrong, or the account is not active."""


@dataclass(frozen=True)
class IssuedSession:
    token: str
    expires_at: datetime
    account: StaffAccount


class AccountStore(Protocol):
    def find_by_username(self, username: str) -> StaffAccount | None: ...


class SessionStore(Protocol):
    def add(self, account: StaffAccount, token_hash: str, expires_at: datetime) -> None: ...

    def find(self, token_hash: str) -> tuple[StaffAccount, datetime] | None: ...

    def delete(self, token_hash: str) -> None: ...


class Authenticator:
    def __init__(
        self, accounts: AccountStore, sessions: SessionStore, now: Callable[[], datetime], lifetime: timedelta
    ) -> None:
        self._accounts = accounts
        self._sessions = sessions
        self._now = now
        self._lifetime = lifetime

    def log_in(self, username: str, password: str) -> IssuedSession:
        account = self._accounts.find_by_username(username.strip().lower())
        password_hash = account.password_hash if account else UNKNOWN_ACCOUNT_HASH
        password_is_correct = verify_password(password, password_hash)

        # One error for every case, so that it does not reveal which accounts exist
        if account is None or not password_is_correct or not account.active:
            raise InvalidCredentialsError

        token = new_token()
        expires_at = self._now() + self._lifetime
        self._sessions.add(account, hash_token(token), expires_at)
        return IssuedSession(token, expires_at, account)

    def account_for(self, token: str) -> StaffAccount | None:
        """Return the account that owns the session, or None if the session is not valid any more."""
        found = self._sessions.find(hash_token(token))
        if found is None:
            return None
        account, expires_at = found
        if expires_at <= self._now() or not account.active:
            return None
        return account

    def log_out(self, token: str) -> None:
        self._sessions.delete(hash_token(token))
