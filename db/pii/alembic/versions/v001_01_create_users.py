from db.common.sql_runner import run_sql_file

revision = "v001_01"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    run_sql_file("pii/schema/v001_01_create_users.sql")


def downgrade() -> None:
    pass
