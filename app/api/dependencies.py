from collections.abc import AsyncIterator
from typing import Annotated

from fastapi.params import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import session_factory
from app.repositories.category import CategoryRepository
from app.services.category import CategoryService


async def get_db() -> AsyncIterator[AsyncSession]:
    async with session_factory() as session:
        yield session


def get_category_service(
    session: Annotated[AsyncSession, Depends(get_db)],
) -> CategoryService:
    repository = CategoryRepository(session)
    return CategoryService(repository)
