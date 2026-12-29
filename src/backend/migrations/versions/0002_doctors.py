"""Create the doctors table

Revision ID: 0002
Revises: 0001
"""

import sqlalchemy as sa
from alembic import op

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "doctors",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("full_name", sa.String(200), nullable=False),
        sa.Column("specialisation", sa.String(100), nullable=False),
        sa.CheckConstraint("trim(full_name) <> ''", name="ck_doctors_full_name_not_blank"),
        sa.CheckConstraint("trim(specialisation) <> ''", name="ck_doctors_specialisation_not_blank"),
    )


def downgrade() -> None:
    op.drop_table("doctors")
