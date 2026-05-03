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

SQL ファイルは `sql/` に置き、Alembic の revision から順番に実行します。

```text
sql/
  V1__create_todos.sql
  V2__insert_initial_todos.sql
  V3__insert_initial_todos.sql

migrations/versions/
  001_create_todos.py
  002_insert_initial_todos.py
  003_insert_initial_todos.py
```

手動で migration を実行する場合:

```bash
uv run alembic upgrade head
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
mysql -h 127.0.0.1 -P 3306 -u app_user -p app_db < sql/V1__create_todos.sql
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
