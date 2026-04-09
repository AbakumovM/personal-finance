# --- Базовый слой ---
FROM python:3.13-slim-bookworm AS base

WORKDIR /app

# Устанавливаем зависимости uv как системные
COPY --from=ghcr.io/astral-sh/uv:0.4.26 /uv /usr/local/bin/uv
RUN chmod +x /usr/local/bin/uv

# --- Сборка зависимостей ---
FROM base AS builder

# Копируем файлы зависимостей
COPY pyproject.toml uv.lock ./

# Устанавливаем зависимости в системный uv (он кэширует их)
RUN uv sync --locked --no-dev

# --- Финальный образ ---
FROM base AS final

# Создаём непривилегированного пользователя
RUN useradd --create-home --shell /bin/bash app

# Копируем установленные зависимости из builder
COPY --from=builder --chown=app /app/.venv .venv

# Копируем исходный код
COPY --chown=app . .

# Переключаемся на непривилегированного пользователя
USER app

# Указываем путь к виртуальному окружению
ENV VIRTUAL_ENV=/app/.venv \
    PATH="/app/.venv/bin:$PATH"

# Порт, который будет использоваться
EXPOSE 8000

# Запуск приложения
CMD ["uv", "run", "uvicorn", "src.run:app", "--host", "0.0.0.0", "--port", "8000"]