from alembic import command
from alembic.config import Config


def run_migrations() -> None:
    for section in ("app", "pii"):
        alembic_cfg = Config("alembic.ini", ini_section=section)
        command.upgrade(alembic_cfg, "head")
