"""Create one demo account for each role: uv run python -m app.seed

For development and tests only. The password comes from the variable DEMO_PASSWORD.
"""

import os
import sys

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_engine
from app.models import Role, StaffAccount
from app.passwords import hash_password

DEMO_ACCOUNTS = [
    ("reception", "Rita Reception", Role.RECEPTIONIST),
    ("doctor", "Diego Doctor", Role.DOCTOR),
    ("admin", "Ada Administrator", Role.ADMINISTRATOR),
]


def seed(db: Session, password: str) -> list[str]:
    """Add the accounts that are missing and return their usernames. Existing accounts do not change."""
    existing = set(db.scalars(select(StaffAccount.username)))
    created = [account for account in DEMO_ACCOUNTS if account[0] not in existing]
    for username, full_name, role in created:
        db.add(StaffAccount(username=username, full_name=full_name, role=role, password_hash=hash_password(password)))
    return [username for username, _, _ in created]


def main() -> None:
    password = os.environ.get("DEMO_PASSWORD", "")
    if len(password) < 8:
        sys.exit("Set DEMO_PASSWORD to a password of at least 8 characters.")
    with Session(get_engine()) as db, db.begin():
        created = seed(db, password)
    print(f"Accounts created: {', '.join(created) or 'none, they already existed'}")


if __name__ == "__main__":
    main()
