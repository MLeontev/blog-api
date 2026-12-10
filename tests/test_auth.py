from uuid import uuid4

from fastapi.testclient import TestClient


def test_register_user(client: TestClient) -> None:
    data = {
        "login": f"login_{uuid4().hex}",
        "first_name": "Имя",
        "last_name": "Фамилия",
        "password": "test-password",
    }
    url = "/api/v1/auth/register"

    response = client.post(url, json=data)

    assert response.status_code == 201
    body = response.json()
    assert isinstance(body["id"], int)
    assert body == {
        "id": body["id"],
        "login": data["login"],
        "first_name": data["first_name"],
        "last_name": data["last_name"],
    }

    duplicate = client.post(url, json=data)
    assert duplicate.status_code == 409


def test_login_and_refresh_tokens(client: TestClient) -> None:
    credentials = {
        "login": f"login_{uuid4().hex}",
        "password": "test-password",
    }
    base = "/api/v1/auth"

    registration = client.post(
        f"{base}/register",
        json={**credentials, "first_name": "Имя", "last_name": "Фамилия"},
    )
    assert registration.status_code == 201

    failed_login = client.post(
        f"{base}/login",
        json={**credentials, "password": "wrong-pass"},
    )
    assert failed_login.status_code == 401

    login = client.post(f"{base}/login", json=credentials)
    assert login.status_code == 200
    tokens = login.json()
    assert tokens["access_token"]
    assert tokens["refresh_token"]
    assert tokens["token_type"] == "bearer"

    refresh_data = {"refresh_token": tokens["refresh_token"]}
    refreshed = client.post(f"{base}/refresh", json=refresh_data)
    assert refreshed.status_code == 200
    new_tokens = refreshed.json()
    assert new_tokens["access_token"]
    assert new_tokens["refresh_token"]
    assert new_tokens["refresh_token"] != tokens["refresh_token"]

    reused = client.post(f"{base}/refresh", json=refresh_data)
    assert reused.status_code == 401


def test_change_password(client: TestClient) -> None:
    base = "/api/v1/auth"
    credentials = {
        "login": f"login_{uuid4().hex}",
        "password": "old-password",
    }
    new_password = "new-password"

    registration = client.post(
        f"{base}/register",
        json={**credentials, "first_name": "Имя", "last_name": "Фамилия"},
    )
    assert registration.status_code == 201

    login = client.post(f"{base}/login", json=credentials)
    assert login.status_code == 200
    tokens = login.json()
    headers = {"Authorization": f"Bearer {tokens['access_token']}"}

    passwords = {
        "old_password": credentials["password"],
        "new_password": new_password,
    }
    wrong_password = client.post(
        f"{base}/change-password",
        headers=headers,
        json={**passwords, "old_password": "wrong-pass"},
    )
    assert wrong_password.status_code == 400

    changed = client.post(
        f"{base}/change-password", headers=headers, json=passwords
    )
    assert changed.status_code == 204
    assert changed.content == b""

    old_login = client.post(f"{base}/login", json=credentials)
    assert old_login.status_code == 401

    old_refresh = client.post(
        f"{base}/refresh", json={"refresh_token": tokens["refresh_token"]}
    )
    assert old_refresh.status_code == 401

    new_login = client.post(
        f"{base}/login", json={**credentials, "password": new_password}
    )
    assert new_login.status_code == 200
