from pathlib import Path

from alembic import op


def _split_sql_statements(sql: str) -> list[str]:
    delimiter = ";"
    statement_lines: list[str] = []
    statements: list[str] = []

    for line in sql.splitlines():
        stripped = line.strip()
        if stripped.upper().startswith("DELIMITER "):
            delimiter = stripped.split(None, 1)[1]
            continue

        statement_lines.append(line)
        if stripped.endswith(delimiter):
            statement = "\n".join(statement_lines).strip()
            statement = statement[: -len(delimiter)].strip()
            if statement:
                statements.append(statement)
            statement_lines = []

    trailing_statement = "\n".join(statement_lines).strip()
    if trailing_statement:
        statements.append(trailing_statement)

    return statements


def run_sql_file(relative_path: str) -> None:
    sql_path = Path(__file__).resolve().parents[1] / relative_path
    statements = _split_sql_statements(sql_path.read_text(encoding="utf-8"))
    for statement in statements:
        op.execute(statement)
