from uuid import uuid4

import httpx


def test_publish_article() -> None:
    credentials = {
        "login": f"e2e_{uuid4().hex}",
        "password": "test-password",
    }

    with httpx.Client(base_url="http://127.0.0.1:18080") as client:
        # Регистрация пользователя
        registered = client.post(
            "/api/v1/auth/register",
            json={
                **credentials,
                "first_name": "Имя",
                "last_name": "Фамилия",
            },
        )
        assert registered.status_code == 201, registered.text

        # Логин
        logged_in = client.post("/api/v1/auth/login", json=credentials)
        assert logged_in.status_code == 200, logged_in.text
        access_token = logged_in.json()["access_token"]
        headers = {"Authorization": f"Bearer {access_token}"}

        # Получение категорий статей
        categories = client.get("/api/v1/categories")
        assert categories.status_code == 200, categories.text
        category_items = categories.json()
        assert category_items

        # Создание черновика статьи
        article_data = {
            "title": "E2E-тест",
            "content": "Текст статьи E2E-теста",
            "category_id": category_items[0]["id"],
        }
        created = client.post(
            "/api/v1/articles", json=article_data, headers=headers
        )
        assert created.status_code == 201, created.text
        draft = created.json()
        assert draft["status"] == "draft"
        article_url = f"/api/v1/articles/{draft['id']}"

        # До публикации черновик недоступен без авторизации
        assert client.get(article_url).status_code == 404

        # Публикация статьи
        published = client.post(f"{article_url}/publish", headers=headers)
        assert published.status_code == 200, published.text

        # После публикации статью можно прочитать без авторизации
        visible = client.get(article_url)
        assert visible.status_code == 200, visible.text
        article = visible.json()
        assert article["status"] == "published"
        assert article["title"] == article_data["title"]
        assert article["content"] == article_data["content"]
