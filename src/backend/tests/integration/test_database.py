import pytest
from alembic import command
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.models import StaffAccount
from app.seed import seed


def test_the_migrations_create_the_same_tables_as_the_models(engine, alembic_config):
    command.check(alembic_config)  # raises an error if there is a difference


def test_the_database_rejects_an_unsupported_role(db):
    db.add(StaffAccount(username="nina", full_name="Nina Nurse", role="nurse", password_hash="-"))

    with pytest.raises(IntegrityError, match="ck_staff_accounts_role"):
        db.flush()


def test_the_demo_accounts_are_created_only_once(db):
    assert seed(db, "demo password") == ["reception", "doctor", "admin"]
    db.flush()

    assert seed(db, "another password") == []
    assert len(db.scalars(select(StaffAccount)).all()) == 3
