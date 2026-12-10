from collections.abc import Iterator

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from testcontainers.postgres import PostgresContainer


@pytest.fixture(scope="session")
def client() -> Iterator[TestClient]:
    with (
        PostgresContainer(
            "postgres:18", dbname="blog_test", driver="psycopg"
        ) as postgres,
        pytest.MonkeyPatch.context() as env,
    ):
        env.setenv("DATABASE_URL", postgres.get_connection_url())
        env.setenv("JWT_SECRET", "blog-api-test-secret")

        command.upgrade(Config("alembic.ini"), "head")

        from main import app

        with TestClient(app) as test_client:
            yield test_client
