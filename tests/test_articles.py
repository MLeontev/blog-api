from collections.abc import Callable

from fastapi.testclient import TestClient


def test_article_crud_and_publish(
    client: TestClient,
    make_auth_headers: Callable[[], dict[str, str]],
) -> None:
    author = make_auth_headers()
    other_user = make_auth_headers()

    categories = client.get("/api/v1/categories")
    assert categories.status_code == 200
    category_id = categories.json()[0]["id"]

    created = client.post(
        "/api/v1/articles",
        headers=author,
        json={
            "title": "Черновик статьи",
            "content": "Текст статьи",
            "category_id": category_id,
        },
    )
    assert created.status_code == 201
    draft = created.json()
    assert draft["status"] == "draft"
    assert draft["published_at"] is None

    url = f"/api/v1/articles/{draft['id']}"
    assert client.get(url).status_code == 404
    assert client.get(url, headers=author).status_code == 200

    published = client.post(f"{url}/publish", headers=author)
    assert published.status_code == 200
    assert published.json()["status"] == "published"
    assert published.json()["published_at"] is not None
    assert client.get(url).status_code == 200

    changes = {"title": "Новое название"}
    foreign_patch = client.patch(url, headers=other_user, json=changes)
    assert foreign_patch.status_code == 404
    assert client.delete(url, headers=other_user).status_code == 404

    updated = client.patch(url, headers=author, json=changes)
    assert updated.status_code == 200

    read = client.get(url)
    assert read.status_code == 200
    assert read.json()["title"] == changes["title"]

    forbidden = client.delete(url, headers=other_user)
    assert forbidden.status_code == 404
    assert client.get(url).status_code == 200

    deleted = client.delete(url, headers=author)
    assert deleted.status_code == 204
    assert client.get(url).status_code == 404


def test_article_lists_and_pagination(
    client: TestClient,
    make_auth_headers: Callable[[], dict[str, str]],
) -> None:
    author = make_auth_headers()
    other_user = make_auth_headers()
    url = "/api/v1/articles"

    categories = client.get("/api/v1/categories")
    assert categories.status_code == 200
    category_id = categories.json()[0]["id"]
    other_category_id = categories.json()[1]["id"]

    params = {"category_id": category_id, "page_size": 1}
    before = client.get(url, params=params)
    assert before.status_code == 200
    expected_total = before.json()["total_items"] + 2

    first_published_id = _create_article(client, author, category_id, True)
    _create_article(client, author, category_id, True)
    _create_article(client, author, other_category_id, True)

    draft_id = _create_article(client, author, category_id)
    _create_article(client, author, other_category_id)
    _create_article(client, other_user, category_id)

    public = client.get(url, params={**params, "page": 2})
    assert public.status_code == 200
    page = public.json()
    assert [item["id"] for item in page["items"]] == [first_published_id]
    assert page["page"] == 2
    assert page["total_items"] == expected_total
    assert page["total_pages"] == expected_total

    mine = client.get(
        f"{url}/mine",
        headers=author,
        params={"status": "draft", "category_id": category_id},
    )
    assert mine.status_code == 200
    my_page = mine.json()
    assert [item["id"] for item in my_page["items"]] == [draft_id]
    assert my_page["total_items"] == 1


def _create_article(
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
