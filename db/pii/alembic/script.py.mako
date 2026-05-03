"""${message}

Revision ID: ${up_revision}
Revises: ${down_revision | comma,n}
Create Date: ${create_date}
"""

from collections.abc import Sequence

from db.common.sql_runner import run_sql_file

revision: str = ${repr(up_revision)}
down_revision: str | Sequence[str] | None = ${repr(down_revision)}
branch_labels: str | Sequence[str] | None = ${repr(branch_labels)}
depends_on: str | Sequence[str] | None = ${repr(depends_on)}


def upgrade() -> None:
    # Keep one Alembic version file mapped to one SQL file.
    # Example:
    # run_sql_file("pii/schema/v001_01_create_users.sql")
    pass


def downgrade() -> None:
    pass
