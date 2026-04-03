# Personal Finance Management Platform

Backend-платформа для управления личными финансами, построенная на **FastAPI** с **Clean Architecture**.

## Возможности

- Регистрация и аутентификация (JWT)
- Управление счетами (банковские, наличные, кредитные карты)
- Мультивалютность
- Транзакции с категоризацией и тегами
- Бюджеты и финансовые цели
- Аналитика и экспорт отчётов

## Стек

| Компонент | Технология |
|-----------|------------|
| Framework | FastAPI |
| Database | PostgreSQL + SQLAlchemy (async) |
| Migrations | Alembic |
| Cache | Redis |
| Auth | JWT (python-jose + bcrypt) |
| Validation | Pydantic |
| Package manager | uv |
| Testing | pytest + pytest-asyncio |
| Linting | ruff, mypy |
| Containers | Docker, Docker Compose |

## Архитектура

Clean Architecture — зависимости направлены внутрь:

```
Presentation (FastAPI routers, schemas, DI)
    └── Application (Use Cases, DTOs, interfaces)
        └── Domain (Entities, Value Objects, Repository interfaces)
            ← Infrastructure (SQLAlchemy, Redis, external services)
```

## Быстрый старт

```bash
# Клонирование
git clone https://github.com/AbakumovM/personal-finance.git
cd personal-finance

# Зависимости
uv sync

# Переменные окружения
cp .env.example .env
# отредактируй .env

# Запуск инфраструктуры
docker compose up -d

# Миграции
uv run alembic upgrade head

# Запуск сервера
uv run uvicorn src.setup.fastapi_setup:create_fastapi_app --factory --reload
```

## Тестирование

```bash
uv run pytest                        # все тесты
uv run pytest tests/unit/            # unit тесты
uv run pytest tests/integration/     # integration тесты
uv run pytest --cov=src              # с покрытием
```

## Качество кода

```bash
uv run ruff check src/               # линтинг
uv run ruff format src/              # форматирование
uv run mypy src/                     # проверка типов
```

## Структура проекта

```
src/
├── domain/           # Entities, Value Objects, Repository interfaces
├── application/      # Use Cases, DTOs, Application interfaces
├── infrastructure/   # Database, Redis, external services
├── presentation/     # FastAPI routers, schemas, dependencies
└── setup/            # App factory, configuration
tests/
├── unit/             # Domain & Application tests (no DB)
└── integration/      # Tests with real database
```

## API Documentation

После запуска сервера:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## License

MIT
