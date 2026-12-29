from datetime import datetime
from enum import StrEnum

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Role(StrEnum):
    """The only three staff roles of the system (FR-18)."""

    RECEPTIONIST = "receptionist"
    DOCTOR = "doctor"
    ADMINISTRATOR = "administrator"


class Base(DeclarativeBase):
    pass


class StaffAccount(Base):
    __tablename__ = "staff_accounts"
    __table_args__ = (
        CheckConstraint("role IN ('receptionist', 'doctor', 'administrator')", name="ck_staff_accounts_role"),
        CheckConstraint("username = lower(username)", name="ck_staff_accounts_username_lowercase"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(100), unique=True)
    full_name: Mapped[str] = mapped_column(String(200))
    password_hash: Mapped[str] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(String(20))
    active: Mapped[bool] = mapped_column(default=True)


class LoginSession(Base):
    __tablename__ = "login_sessions"

    id: Mapped[int] = mapped_column(primary_key=True)
    account_id: Mapped[int] = mapped_column(ForeignKey("staff_accounts.id", ondelete="CASCADE"), index=True)
    token_hash: Mapped[str] = mapped_column(String(64), unique=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))

    account: Mapped[StaffAccount] = relationship()


class Doctor(Base):
    """A doctor that receives appointments (FR-05). It is not the account that a doctor uses to sign in."""

    __tablename__ = "doctors"
    __table_args__ = (
        CheckConstraint("trim(full_name) <> ''", name="ck_doctors_full_name_not_blank"),
        CheckConstraint("trim(specialisation) <> ''", name="ck_doctors_specialisation_not_blank"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    full_name: Mapped[str] = mapped_column(String(200))
    specialisation: Mapped[str] = mapped_column(String(100))
