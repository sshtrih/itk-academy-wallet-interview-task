# Wallet API

FastAPI, PostgreSQL, Alembic, Docker Compose.

## Эндпоинты

| Метод | Путь |
|-------|------|
| `POST` | `/api/v1/wallets/{uuid}/operation` (`DEPOSIT` \| `WITHDRAW`, положительный `amount`) |
| `GET` | `/api/v1/wallets/{uuid}` |

[Swagger](http://localhost:8000/docs)

## Конфигурация

```bash
cp .env.example .env
```

Заполните `.env`: `POSTGRES_*`, `DB_HOST`, `DB_PORT`, `APP_*`.

## Запуск

```bash
docker compose up --build
```

## Тесты

Зависимости:

```bash
pip install -e ".[dev]"
```

### Обычный прогон

Без `TEST_DATABASE_URL` используется SQLite; `tests/test_concurrency.py` помечается `skipped`.

```bash
python -m pytest -q --disable-plugin-autoload -p pytest_asyncio.plugin
```

### Полный прогон (PostgreSQL)

Создайте базу `wallet_test`, в URL подставьте `POSTGRES_USER` и `POSTGRES_PASSWORD` из `.env`:

```bash
docker compose up -d db
docker compose exec db psql -U postgres -d postgres -c "CREATE DATABASE wallet_test;"
TEST_DATABASE_URL="postgresql+asyncpg://postgres:ПАРОЛЬ@localhost:5432/wallet_test" \
python -m pytest -q --disable-plugin-autoload -p pytest_asyncio.plugin
```

### Линтер

```bash
python -m ruff check .
```
