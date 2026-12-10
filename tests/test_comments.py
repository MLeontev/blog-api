from collections.abc import Callable

from fastapi.testclient import TestClient

from tests.helpers import create_article


def test_comment_lifecycle(
    client: TestClient,
    make_auth_headers: Callable[[], dict[str, str]],
) -> None:
    article_author = make_auth_headers()
    comment_author = make_auth_headers()

    categories = client.get("/api/v1/categories")
    assert categories.status_code == 200
    category_id = categories.json()[0]["id"]
    article_id = create_article(client, article_author, category_id, True)

    article_url = f"/api/v1/articles/{article_id}"
    comments_url = f"{article_url}/comments"

    anonymous = client.post(comments_url, json={"content": "Комментарий"})
    assert anonymous.status_code == 401

    blank = client.post(
        comments_url, headers=comment_author, json={"content": "   "}
    )
    assert blank.status_code == 422

    created = client.post(
        comments_url,
        headers=comment_author,
        json={"content": "Комментарий-1"},
    )
    assert created.status_code == 201
    comment = created.json()
    comment_url = f"/api/v1/comments/{comment['id']}"

    another = client.post(
        comments_url,
        headers=article_author,
        json={"content": "Комментарий-2"},
    )
    assert another.status_code == 201
    another_id = another.json()["id"]

    params = {"author_id": comment["author_id"]}
    filtered = client.get(comments_url, params=params)
    assert filtered.status_code == 200
    assert [item["id"] for item in filtered.json()["items"]] == [comment["id"]]

    changes = {"content": "Измененный комментарий"}
    foreign_patch = client.patch(
        comment_url, headers=article_author, json=changes
    )
    assert foreign_patch.status_code == 404
    foreign_delete = client.delete(comment_url, headers=article_author)
    assert foreign_delete.status_code == 404

    updated = client.patch(comment_url, headers=comment_author, json=changes)
    assert updated.status_code == 200
    read = client.get(comments_url, params=params)
    assert read.status_code == 200
    assert read.json()["items"][0]["content"] == changes["content"]

    deleted = client.delete(comment_url, headers=comment_author)
    assert deleted.status_code == 204
    remaining = client.get(comments_url)
    assert remaining.status_code == 200
    assert [item["id"] for item in remaining.json()["items"]] == [another_id]

    deleted_article = client.delete(article_url, headers=article_author)
    assert deleted_article.status_code == 204
    cascaded = client.delete(
        f"/api/v1/comments/{another_id}", headers=article_author
    )
    assert cascaded.status_code == 404
