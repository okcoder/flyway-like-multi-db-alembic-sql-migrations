from alembic import op

from migrations.sql_runner import run_sql_file

revision = "001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    run_sql_file("V1__create_todos.sql")


def downgrade() -> None:
    op.execute("DROP TABLE IF EXISTS todos")
