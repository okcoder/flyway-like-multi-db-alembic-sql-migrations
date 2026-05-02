# my-python-api

FastAPI + SQLAlchemy + mysql-connector-python + MySQL 8.0.35 の API プロジェクトです。

## 開発環境

- Python 3.13
- uv
- FastAPI
- SQLAlchemy
- mysql-connector-python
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

## 確認

```bash
curl http://localhost:8000/health
curl http://localhost:8000/db-health
```

ホストPCから MySQL に接続する場合は `localhost:3306` を使います。

```bash
mysql -h 127.0.0.1 -P 3306 -u app_user -p app_db
```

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

