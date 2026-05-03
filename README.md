# my-python-api

FastAPI + SQLAlchemy + mysql-connector-python + MySQL 8.0.35 の API プロジェクトです。

## 開発環境

- Python 3.13
- uv
- FastAPI
- SQLAlchemy
- mysql-connector-python
- Alembic
- MySQL 8.0.35
- Dev Container

## 起動

VS Code / Cursor などで Dev Container を開きます。

Dev Container 用の Compose ファイルは `.devcontainer/docker-compose.yml` です。

コンテナ内で依存関係を同期します。

```bash
uv sync
```

API を起動します。

```bash
uv run uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

アプリ起動時に Alembic が未適用の migration を自動実行します。

## Migration

DB 関連ファイルは `db/` 配下にまとめます。

このプロジェクトでは、local のみ Alembic を利用します。dev / stg / prod は mysql クライアントで SQL を手動実行します。

```text
db/
├── alembic/
│   ├── env.py
│   ├── script.py.mako
│   ├── sql_runner.py
│   └── versions/
│       ├── v001_01_create_todos.py
│       ├── v001_02_insert_initial_todos.py
│       └── v001_03_insert_initial_todos.py
├── schema/
│   └── v001_01_create_todos.sql
└── data/
    ├── local/
    │   ├── v001_02_insert_initial_todos.sql
    │   └── v001_03_insert_initial_todos.sql
    ├── dev/
    ├── stg/
    └── prod/
```

### ディレクトリの役割

```text
db/alembic/  local用のAlembic実行基盤
db/schema/   全環境共通のDDL
db/data/     環境別の初期データ
```

`schema` は全環境で同じSQLを使います。`data` は local / dev / stg / prod ごとにSQLを分けます。

### 命名規則

SQL と Alembic version file は 1:1 にします。

```text
db/alembic/versions/v001_01_create_todos.py
  -> db/schema/v001_01_create_todos.sql

db/alembic/versions/v001_02_insert_initial_todos.py
  -> db/data/local/v001_02_insert_initial_todos.sql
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
```

### local の実行

local ではアプリ起動時に Alembic が未適用の migration を自動実行します。

手動で Alembic を実行する場合:

```bash
uv run alembic upgrade head
```

Alembic version file は、対応するSQLを1つだけ実行します。

```python
def upgrade() -> None:
    run_sql_file("schema/v001_01_create_todos.sql")
```

data SQL の場合は local 用SQLだけを呼びます。

```python
def upgrade() -> None:
    run_sql_file("data/local/v001_02_insert_initial_todos.sql")
```

`downgrade()` は原則 `pass` にします。rollback が必要な場合は、自動down migrationではなく、対象環境とデータ状況を確認して個別SQLで対応します。

### dev / stg / prod の実行

dev / stg / prod では Alembic を使わず、mysql クライアントでSQLを実行します。

schema SQL は全環境共通です。

```bash
mysql -h <host> -P <port> -u <user> -p <database> < db/schema/v001_01_create_todos.sql
```

data SQL は環境ごとのディレクトリから選びます。

```bash
mysql -h <host> -P <port> -u <user> -p <database> < db/data/dev/v<number>_<name>.sql
mysql -h <host> -P <port> -u <user> -p <database> < db/data/stg/v<number>_<name>.sql
mysql -h <host> -P <port> -u <user> -p <database> < db/data/prod/v<number>_<name>.sql
```

prod の `data` には、サンプルデータではなく必須マスタデータだけを置きます。local / dev / stg 用の初期データを prod で実行しないでください。

### 新しいDB変更を追加する手順

1. `db/schema/` または `db/data/<env>/` にSQLを追加します。
2. 同じ番号・同じ名前で `db/alembic/versions/` にPython fileを追加します。
3. Python file の `upgrade()` から対応するSQLを1つだけ呼びます。
4. dev / stg / prod で実行する必要があるdata SQLは、各環境ディレクトリに同じ番号で用意します。

例:

```text
db/alembic/versions/v002_01_add_users.py
db/schema/v002_01_add_users.sql

db/alembic/versions/v002_02_insert_user_roles.py
db/data/local/v002_02_insert_user_roles.sql
db/data/dev/v002_02_insert_user_roles.sql
db/data/stg/v002_02_insert_user_roles.sql
db/data/prod/v002_02_insert_user_roles.sql
```

## 確認

```bash
curl http://localhost:8000/health
curl http://localhost:8000/db-health
```

TODO API の確認:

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

ホストPCから MySQL に接続する場合は `localhost:3306` を使います。

```bash
mysql -h 127.0.0.1 -P 3306 -u app_user -p app_db
```

Trigger を含む SQL を手動実行する場合:

```bash
mysql -h 127.0.0.1 -P 3306 -u app_user -p app_db < db/schema/v001_01_create_todos.sql
```

Binary log が有効な MySQL で `ERROR 1419 (HY000)` が出る場合は、DB管理者権限で `log_bin_trust_function_creators=1` を有効化してから実行します。

## Codex IDE 拡張

Dev Container 内では VS Code / Cursor の Codex IDE 拡張を利用します。

推奨拡張:

```text
openai.chatgpt
```

この構成では `codex` CLI はインストールしません。IDE 上の Codex パネルから ChatGPT アカウントでログインして利用します。

認証について:

- Codex IDE 拡張のログインは、基本的に拡張機能側で管理されます。
- ホスト側に `OPENAI_API_KEY` が設定されている場合は、Dev Container 内にも引き継がれます。
- 既存の Codex CLI 認証情報用に、ホストの `~/.codex` も `/home/vscode/.codex` に bind mount しています。
