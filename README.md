# flyway-like-multi-db-alembic-sql-migrations

multi-database Alembic + Flyway-like SQL migration の実現方法を示すサンプルプロジェクトです。

Alembic は migration履歴管理とlocal自動実行のために使い、DDL / data の実体は Flyway 風の version付きSQLファイルとして管理します。FastAPI API はmigration結果を確認するための補助的な確認口です。

## What This Sample Demonstrates

- 複数DBのmigration管理
- DBごとの接続URL、接続ユーザー、権限の分離
- DBごとのAlembic環境と `alembic_version` 管理
- Flyway風のversion付きSQLファイル管理
- `py:sql = 1:1` の薄いAlembic wrapper
- localではAlembicで自動実行
- dev / stg / prodではmysqlクライアントでSQLを手動実行可能
- triggerを含むSQLの実行

## Architecture

このサンプルでは、通常業務データ用DBと個人情報用DBを分けます。

```text
app DB
  接続URL: DATABASE_URL
  local DB: app_db
  local user: app_user
  Alembic: db/app/alembic
  SQL: db/app/schema, db/app/data

pii DB
  接続URL: PII_DATABASE_URL
  local DB: pii_db
  local user: pii_user
  Alembic: db/pii/alembic
  SQL: db/pii/schema, db/pii/data
```

`app` と `pii` は、接続先DB、接続ユーザー、権限、Alembic version table を分けます。MySQLではスキーマはデータベースに相当します。PII用SQLにはDB名を直接書かず、接続先DBを環境ごとに切り替えます。

## Directory Layout

```text
db/
├── common/
│   └── sql_runner.py
├── app/
│   ├── alembic/
│   │   ├── env.py
│   │   ├── script.py.mako
│   │   └── versions/
│   │       ├── v001_01_create_todos.py
│   │       ├── v001_02_insert_initial_todos.py
│   │       └── v001_03_insert_initial_todos.py
│   ├── schema/
│   │   └── v001_01_create_todos.sql
│   └── data/
│       ├── local/
│       │   ├── v001_02_insert_initial_todos.sql
│       │   └── v001_03_insert_initial_todos.sql
│       ├── dev/
│       ├── stg/
│       └── prod/
└── pii/
    ├── alembic/
    │   ├── env.py
    │   ├── script.py.mako
    │   └── versions/
    │       └── v001_01_create_users.py
    ├── schema/
    │   └── v001_01_create_users.sql
    └── data/
        ├── local/
        ├── dev/
        ├── stg/
        └── prod/
```

```text
db/common/  SQL実行の共通処理
db/app/     通常業務データ用DBのAlembic、DDL、環境別初期データ
db/pii/     個人情報用DBのAlembic、DDL、環境別初期データ
```

## Migration Strategy

localではAlembicを使います。アプリ起動時に `app` と `pii` の両方を `upgrade head` します。

```text
app startup
  -> uv run alembic -n app upgrade head
  -> uv run alembic -n pii upgrade head
```

dev / stg / prodではAlembicを使わず、mysqlクライアントでSQLを手動実行する想定です。

```text
app SQL -> app DBへapp用ユーザーで実行
pii SQL -> pii DBへPII専用ユーザーで実行
```

`schema` は全環境で同じSQLを使います。`data` は local / dev / stg / prod ごとにSQLを分けます。

## Naming Rules

Alembic version file と SQL file は 1:1 にします。

```text
db/app/alembic/versions/v001_01_create_todos.py
  -> db/app/schema/v001_01_create_todos.sql

db/app/alembic/versions/v001_02_insert_initial_todos.py
  -> db/app/data/local/v001_02_insert_initial_todos.sql

db/pii/alembic/versions/v001_01_create_users.py
  -> db/pii/schema/v001_01_create_users.sql
```

番号は以下の意味です。

```text
v      versionを表すprefix
001    main version。ひとまとまりのDB変更単位
_01    main version内の実行順
_02    main version内の実行順
```

例:

```text
v001_01_create_todos.sql
v001_02_insert_initial_todos.sql
v001_03_insert_initial_todos.sql
v001_01_create_users.sql
```

Alembic version file は、対応するSQLを1つだけ実行する薄いwrapperです。

```python
from db.common.sql_runner import run_sql_file


def upgrade() -> None:
    run_sql_file("app/schema/v001_01_create_todos.sql")
```

## Local Setup

VS Code / Cursor などで Dev Container を開きます。

Dev Container用のComposeファイルは `.devcontainer/docker-compose.yml` です。localではMySQL初期化時に `.devcontainer/mysql-init/01-create-pii-db.sql` が `pii_db` と `pii_user` を作成します。

コンテナ内で依存関係を同期します。

```bash
uv sync
```

APIを起動します。

```bash
uv run uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

アプリ起動時に `app` と `pii` の未適用migrationを自動実行します。

## Running Migrations

手動でlocal migrationを実行する場合:

```bash
uv run alembic -n app upgrade head
uv run alembic -n pii upgrade head
```

履歴を確認する場合:

```bash
uv run alembic -n app history
uv run alembic -n pii history
```

現在の適用状態を確認する場合:

```bash
uv run alembic -n app current
uv run alembic -n pii current
```

`downgrade()` は原則 `pass` にします。rollbackが必要な場合は、自動down migrationではなく、対象環境とデータ状況を確認して個別SQLで対応します。

## Verifying Results

APIはmigration結果を確認するための補助的な確認口です。

```bash
curl http://localhost:8000/health
curl http://localhost:8000/db-health
```

TODO APIで `app_db.todos` の作成と初期データを確認できます。

```bash
curl -X POST http://localhost:8000/todos \
  -H 'Content-Type: application/json' \
  -d '{"title":"買い物","description":"牛乳を買う"}'

curl http://localhost:8000/todos

curl -X PATCH http://localhost:8000/todos/1 \
  -H 'Content-Type: application/json' \
  -d '{"completed":true}'

curl -X DELETE http://localhost:8000/todos/1
```

DBで確認する場合:

```bash
mysql -h 127.0.0.1 -P 3306 -u app_user -p app_db
mysql -h 127.0.0.1 -P 3306 -u pii_user -p pii_db
```

期待される状態:

```text
app_db.alembic_version = v001_03
app_db.todos exists
pii_db.alembic_version = v001_01
pii_db.users exists
```

## Manual SQL Execution

dev / stg / prodでは、mysqlクライアントでSQLを実行します。

schema SQL:

```bash
mysql -h <host> -P <port> -u <app_user> -p <app_database> < db/app/schema/v001_01_create_todos.sql
mysql -h <host> -P <port> -u <pii_user> -p <pii_database> < db/pii/schema/v001_01_create_users.sql
```

data SQL:

```bash
mysql -h <host> -P <port> -u <app_user> -p <app_database> < db/app/data/dev/v<number>_<name>.sql
mysql -h <host> -P <port> -u <app_user> -p <app_database> < db/app/data/stg/v<number>_<name>.sql
mysql -h <host> -P <port> -u <app_user> -p <app_database> < db/app/data/prod/v<number>_<name>.sql
```

prodの `data` には、サンプルデータではなく必須マスタデータだけを置きます。local / dev / stg用の初期データをprodで実行しないでください。

dev / stg / prodでは、DDL実行前にDB管理者権限で個人情報用DBの作成とPII専用ユーザーへの権限付与を済ませてください。localのPII接続先を変える場合は `PII_DATABASE_URL` も変更します。

Triggerを含むSQLを手動実行する場合:

```bash
mysql -h 127.0.0.1 -P 3306 -u app_user -p app_db < db/app/schema/v001_01_create_todos.sql
```

Binary logが有効なMySQLで `ERROR 1419 (HY000)` が出る場合は、DB管理者権限で `log_bin_trust_function_creators=1` を有効化してから実行します。

## Adding A New Migration

app DBにDDLを追加する例:

```text
db/app/alembic/versions/v002_01_add_projects.py
db/app/schema/v002_01_add_projects.sql
```

app DBに環境別dataを追加する例:

```text
db/app/alembic/versions/v002_02_insert_project_statuses.py
db/app/data/local/v002_02_insert_project_statuses.sql
db/app/data/dev/v002_02_insert_project_statuses.sql
db/app/data/stg/v002_02_insert_project_statuses.sql
db/app/data/prod/v002_02_insert_project_statuses.sql
```

pii DBにDDLを追加する例:

```text
db/pii/alembic/versions/v002_01_add_user_profiles.py
db/pii/schema/v002_01_add_user_profiles.sql
```

追加手順:

1. 対象DBに応じて `db/app/` または `db/pii/` を選びます。
2. `schema/` または `data/<env>/` にSQLを追加します。
3. 同じ番号・同じ名前で `alembic/versions/` にPython fileを追加します。
4. Python file の `upgrade()` から対応するSQLを1つだけ呼びます。
5. dev / stg / prodで実行する必要があるdata SQLは、各環境ディレクトリに同じ番号で用意します。

## Tech Stack

- Python 3.13
- uv
- Alembic
- MySQL 8.0.35
- mysql-connector-python
- SQLAlchemy
- FastAPI
- Dev Container
