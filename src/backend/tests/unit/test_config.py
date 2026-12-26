import pytest
from pydantic import ValidationError

from app.config import Settings


def test_the_database_url_is_required(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)

    with pytest.raises(ValidationError):
        Settings(_env_file=None)


def test_printing_the_settings_does_not_show_the_database_password():
    settings = Settings(_env_file=None, database_url="postgresql+psycopg://hospital:top-secret@localhost/hospital")

    assert "top-secret" not in repr(settings)
