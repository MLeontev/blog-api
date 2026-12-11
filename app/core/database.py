import os

from sqlalchemy import URL, make_url
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

configured_url = os.getenv("DATABASE_URL")
database_url = (
    make_url(configured_url)
    if configured_url
    else URL.create(
        drivername="postgresql+psycopg",
        username="blog",
        password=os.environ["POSTGRES_PASSWORD"],
        host=os.getenv("POSTGRES_HOST", "127.0.0.1"),
        port=int(os.getenv("POSTGRES_PORT", "5433")),
        database="blog",
    )
)

engine = create_async_engine(database_url)

session_factory = async_sessionmaker(engine, expire_on_commit=False)
