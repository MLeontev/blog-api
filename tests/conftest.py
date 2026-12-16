from asyncio import SelectorEventLoop
from collections.abc import Callable, Iterator
from secrets import token_hex
from uuid import uuid4

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from testcontainers.community.postgres import PostgresContainer


@pytest.fixture(scope="session")
def client() -> Iterator[TestClient]:
    with (
        PostgresContainer(
            "postgres:18", dbname="blog_test", driver="psycopg"
        ) as postgres,
        pytest.MonkeyPatch.context() as env,
    ):
        env.setenv("DATABASE_URL", postgres.get_connection_url())
        env.setenv("JWT_SECRET", token_hex(32))

        command.upgrade(Config("alembic.ini"), "head")

        from main import app

        # Для запуска на Windows
        with TestClient(
            app, backend_options={"loop_factory": SelectorEventLoop}
        ) as test_client:
            yield test_client


@pytest.fixture
def make_auth_headers(
    client: TestClient,
) -> Callable[[], dict[str, str]]:
    def register_and_login() -> dict[str, str]:
        credentials = {
            "login": f"login_{uuid4().hex}",
            "password": "test-password",
        }
        registered = client.post(
            "/api/v1/auth/register",
            json={
                **credentials,
                "first_name": "Имя",
                "last_name": "Фамилия",
            },
        )
        assert registered.status_code == 201

        logged_in = client.post("/api/v1/auth/login", json=credentials)
        assert logged_in.status_code == 200
        access_token = logged_in.json()["access_token"]
        return {"Authorization": f"Bearer {access_token}"}

    return register_and_login
