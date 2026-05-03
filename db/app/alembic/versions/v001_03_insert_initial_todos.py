from db.common.sql_runner import run_sql_file

revision = "v001_03"
down_revision = "v001_02"
branch_labels = None
depends_on = None


def upgrade() -> None:
    run_sql_file("app/data/local/v001_03_insert_initial_todos.sql")


def downgrade() -> None:
    pass
