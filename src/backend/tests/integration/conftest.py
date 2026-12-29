"""The tests of this folder use a real PostgreSQL, started in a temporary container by Testcontainers.

Set TEST_DATABASE_URL to use a database that is already running. Its data is deleted.
"""

import os

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.orm import Session
from testcontainers.community.postgres import PostgresContainer

from app.config import get_settings
from app.database import get_engine
from app.main import app
from app.models import Role, StaffAccount
from app.passwords import hash_password

PASSWORD = "correct horse"


@pytest.fixture(scope="session")
def database_url():
    if url := os.environ.get("TEST_DATABASE_URL"):
        yield url
        return
    with PostgresContainer("postgres:18-alpine", driver="psycopg") as postgres:
        yield postgres.get_connection_url()


@pytest.fixture(scope="session")
def alembic_config():
    return Config("alembic.ini")


@pytest.fixture(scope="session")
def engine(database_url, alembic_config):
    """Create the tables with the real migrations, as in the deployed application."""
    os.environ["DATABASE_URL"] = database_url
    get_settings.cache_clear()
    get_engine.cache_clear()
    command.upgrade(alembic_config, "head")
    yield get_engine()
    get_engine().dispose()


@pytest.fixture
def db(engine):
    """An empty database for each test."""
    with Session(engine) as session:
        session.execute(text("TRUNCATE staff_accounts, login_sessions, doctors RESTART IDENTITY"))
        session.commit()
        yield session


@pytest.fixture
def staff(db):
    """One active account for each role. The username is the name of the role."""
    accounts = {
        role: StaffAccount(username=role, full_name=role.title(), role=role, password_hash=hash_password(PASSWORD))
        for role in Role
    }
    db.add_all(accounts.values())
    db.commit()
    return accounts


@pytest.fixture
def client(staff):
    return TestClient(app)


@pytest.fixture
def sign_in(client):
    """Sign in as a role and return the headers for the next requests."""

    def _sign_in(role):
        response = client.post("/auth/login", json={"username": role, "password": PASSWORD})
        assert response.status_code == 200
        return {"Authorization": f"Bearer {response.json()['token']}"}

    return _sign_in
