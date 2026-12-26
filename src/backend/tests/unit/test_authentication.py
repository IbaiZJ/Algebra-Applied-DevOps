from datetime import UTC, datetime, timedelta

import pytest

from app.authentication import Authenticator, InvalidCredentialsError
from app.models import Role, StaffAccount
from app.passwords import hash_password

START = datetime(2027, 1, 4, 8, 0, tzinfo=UTC)


class FakeAccounts:
    def __init__(self, *accounts):
        self._accounts = {account.username: account for account in accounts}

    def find_by_username(self, username):
        return self._accounts.get(username)


class FakeSessions:
    def __init__(self):
        self.rows = {}

    def add(self, account, token_hash, expires_at):
        self.rows[token_hash] = (account, expires_at)

    def find(self, token_hash):
        return self.rows.get(token_hash)

    def delete(self, token_hash):
        self.rows.pop(token_hash, None)


class FakeClock:
    def __init__(self):
        self.time = START

    def __call__(self):
        return self.time


@pytest.fixture
def rita():
    return StaffAccount(
        username="rita",
        full_name="Rita Reception",
        role=Role.RECEPTIONIST,
        password_hash=hash_password("correct horse"),
        active=True,
    )


@pytest.fixture
def clock():
    return FakeClock()


@pytest.fixture
def sessions():
    return FakeSessions()


@pytest.fixture
def auth(rita, sessions, clock):
    return Authenticator(FakeAccounts(rita), sessions, clock, lifetime=timedelta(hours=8))


def test_valid_credentials_open_a_session_for_the_account(auth, rita):
    issued = auth.log_in("rita", "correct horse")

    assert auth.account_for(issued.token) is rita


def test_the_username_ignores_capital_letters_and_spaces(auth, rita):
    assert auth.log_in(" Rita ", "correct horse").account is rita


@pytest.mark.parametrize(("username", "password"), [("rita", "wrong horse"), ("nobody", "correct horse")])
def test_wrong_credentials_are_rejected(auth, username, password):
    with pytest.raises(InvalidCredentialsError):
        auth.log_in(username, password)


def test_an_inactive_account_cannot_sign_in(auth, rita):
    rita.active = False

    with pytest.raises(InvalidCredentialsError):
        auth.log_in("rita", "correct horse")


def test_the_token_is_not_stored(auth, sessions):
    issued = auth.log_in("rita", "correct horse")

    assert issued.token not in sessions.rows


def test_an_unknown_token_has_no_account(auth):
    assert auth.account_for("made up") is None


@pytest.mark.parametrize(
    ("elapsed", "is_valid"),
    [
        (timedelta(hours=8) - timedelta(seconds=1), True),  # last valid second
        (timedelta(hours=8), False),  # expired
    ],
)
def test_a_session_lasts_eight_hours(auth, clock, elapsed, is_valid):
    issued = auth.log_in("rita", "correct horse")

    clock.time = START + elapsed

    assert (auth.account_for(issued.token) is not None) == is_valid


def test_deactivating_an_account_ends_its_open_sessions(auth, rita):
    issued = auth.log_in("rita", "correct horse")

    rita.active = False

    assert auth.account_for(issued.token) is None


def test_logging_out_ends_the_session(auth):
    issued = auth.log_in("rita", "correct horse")

    auth.log_out(issued.token)

    assert auth.account_for(issued.token) is None
