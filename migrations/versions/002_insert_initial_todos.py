from alembic import op

from migrations.sql_runner import run_sql_file

revision = "002"
down_revision = "001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    run_sql_file("V2__insert_initial_todos.sql")


def downgrade() -> None:
    op.execute("DELETE FROM todos WHERE id IN (1, 2, 3)")
