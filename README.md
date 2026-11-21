# Платформа для блогов

Итоговый проект по дисциплине «Язык Python для разработчиков»

## Локальный запуск

Для запуска необходимы:
* Python 3.14
* uv
* Docker и Docker Compose

Шаги для запуска:

1. Создайте файл `.env` и задайте пароль для локальной базы

    ```dotenv
    POSTGRES_PASSWORD=blog_dev
    ```

2. Запустите контейнер с PostgreSQL

    ```bash
    docker compose up --wait db
    ```

3. Установите зависимости и запустите FastAPI

    ```bash
    uv sync --locked
    uv run --env-file .env fastapi dev main.py
    ```

Документация API доступна в [Swagger UI](http://127.0.0.1:8000/docs)
