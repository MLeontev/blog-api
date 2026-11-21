from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.v1.categories import router as categories_router
from app.seed import seed_categories


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    await seed_categories()
    yield


app = FastAPI(title="Blog API", lifespan=lifespan)
app.include_router(categories_router, prefix="/api/v1")
