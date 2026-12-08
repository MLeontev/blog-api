from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.v1.articles import router as articles_router
from app.api.v1.auth import router as auth_router
from app.api.v1.categories import router as categories_router
from app.api.v1.comments import router as comments_router
from app.seed import seed_categories


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    await seed_categories()
    yield


app = FastAPI(title="Blog API", lifespan=lifespan)

app.include_router(categories_router, prefix="/api/v1")
app.include_router(auth_router, prefix="/api/v1")
app.include_router(articles_router, prefix="/api/v1")
app.include_router(comments_router, prefix="/api/v1")
