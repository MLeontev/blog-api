from fastapi.testclient import TestClient


def create_article(
    client: TestClient,
    headers: dict[str, str],
    category_id: int,
    publish: bool = False,
) -> int:
    created = client.post(
        "/api/v1/articles",
        headers=headers,
        json={
            "title": "Тестовая статья",
            "content": "Текст тестовой статьи",
            "category_id": category_id,
        },
    )
    assert created.status_code == 201
    article_id = created.json()["id"]

    if publish:
        published = client.post(
            f"/api/v1/articles/{article_id}/publish", headers=headers
        )
        assert published.status_code == 200

    return article_id
