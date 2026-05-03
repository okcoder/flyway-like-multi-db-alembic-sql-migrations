INSERT INTO todos (id, title, description, completed)
VALUES (1, '買い物', '牛乳を買う', FALSE)
ON DUPLICATE KEY UPDATE
  title = VALUES(title),
  description = VALUES(description),
  completed = VALUES(completed);

INSERT INTO todos (id, title, description, completed)
VALUES (2, '学習', 'FastAPI の TODO API を動かす', FALSE)
ON DUPLICATE KEY UPDATE
  title = VALUES(title),
  description = VALUES(description),
  completed = VALUES(completed);

INSERT INTO todos (id, title, description, completed)
VALUES (3, '確認', 'Swagger UI でエンドポイントを確認する', TRUE)
ON DUPLICATE KEY UPDATE
  title = VALUES(title),
  description = VALUES(description),
  completed = VALUES(completed);

INSERT INTO todos (id, title, description, completed)
VALUES (4, '改善', 'Alembic で初期データを管理する', FALSE)
ON DUPLICATE KEY UPDATE
  title = VALUES(title),
  description = VALUES(description),
  completed = VALUES(completed);
