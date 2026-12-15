# Платформа для блогов

**Студент:** Леонтьев Максим  
**Программа:** Бэкенд-разработка и архитектура программных систем

## Описание проекта

REST API для блог-платформы. Итоговый проект по дисциплине «Язык Python для разработчиков»

### Функции

* Регистрация, вход, обновление токенов и смена пароля
* Создание черновиков статей, редактирование, публикация и удаление статей
* Просмотр опубликованных статей с фильтрацией по категории и пагинацией
* Просмотр, создание, редактирование и удаление комментариев
* Просмотр категорий статей

### Права доступа

* Без входа можно читать опубликованные статьи, комментарии к ним, просматривать список категорий
* После входа пользователь может создавать черновики статей, просматривать список своих статей и комментировать опубликованные статьи
* Только автор может читать свои черновики, публиковать, редактировать и удалять свои статьи. Изменять и удалять комментарий также может только его автор

### Стек технологий

* Python 3.14, FastAPI, Pydantic, Uvicorn
* PostgreSQL, SQLAlchemy, Alembic
* Docker, Docker Compose
* Pytest, Testcontainers, HTTPX

## Локальный запуск

Для запуска необходимы Docker и Docker Compose. Выполните в корне проекта:

```bash
docker compose up --build
```

При первом запуске PostgreSQL создаст базу данных, Alembic применит миграции, приложение заполнит список категорий. Создавать .env-файл для локального запуска не требуется

После запуска откройте [Swagger UI](http://127.0.0.1:18080/docs)

## Тестирование

Для запуска тестов необходимы uv и запущенный Docker

### Функциональные тесты

Testcontainers автоматически запускает временный контейнер с PostgreSQL для тестов. Функциональные тесты покрывают все 16 эндпоинтов API

Для запуска функциональных тестов выполните в корне проекта:

```bash
uv run pytest -q tests/
```

### Сквозной тест (E2E)

Запустите приложение через Docker Compose. Когда API поднимется, выполните в корне проекта:

```bash
uv run pytest -q examples/test_publish_article.py
```

Тест проверяет публикацию статьи: пользователь регистрируется, выполняет вход, создает черновик и публикует его

До публикации запрос без авторизации получает 404, а после публикации возвращает статью

### Покрытие кода

Функциональные тесты покрывают 95% строк кода в app/.

```bash
uv run pytest -q tests/ --cov=app
```

```text
Name   Stmts   Miss  Cover
TOTAL  646     31    95%
```

## Структура проекта

```text
blog-api/
├── app/
│   ├── api/           # слой маршрутов (эндпоинты и зависимости FastAPI)
│   ├── core/          # подключение к БД и работа с токенами
│   ├── models/        # модели SQLAlchemy
│   ├── schemas/       # схемы запросов и ответов Pydantic
│   ├── repositories/  # слой доступа к данным (репозитории)
│   ├── services/      # слой бизнес-логики (сервисы)
│   └── seed.py        # начальное заполнение категорий
├── migrations/        # миграции Alembic
├── tests/             # функциональные тесты
├── examples/          # сквозной тест (E2E)
├── main.py
├── alembic.ini
├── pyproject.toml
├── uv.lock
├── Dockerfile
└── compose.yaml
```

## Схема базы данных

```mermaid
erDiagram
    users ||..o{ articles : "пишет"
    users ||..o{ comments : "оставляет"
    users ||..o{ refresh_tokens : "имеет"
    articles }o..|| categories : "относится к"
    articles ||..o{ comments : "содержит"

    users {
        int id PK
        varchar(50) login UK
        varchar(50) first_name
        varchar(50) last_name
        varchar(255) password_hash
        timestamptz created_at
    }

    categories {
        int id PK
        varchar(100) name UK
    }

    articles {
        int id PK
        varchar(255) title
        text content
        int author_id FK
        int category_id FK
        article_status status "draft/published"
        timestamptz created_at
        timestamptz published_at
    }

    comments {
        int id PK
        text content
        int article_id FK
        int author_id FK
        timestamptz created_at
    }

    refresh_tokens {
        int id PK
        int user_id FK
        varchar(64) token_hash UK
        timestamptz expires_at
    }
```

### Нормализация

* **1НФ**: все значения атомарны: каждое поле содержит одно значение
* **2НФ**: все первичные ключи простые (столбец id) – частичных зависимостей нет
* **3НФ**: неключевые поля зависят только от ключа – нет транзитивных зависимостей
