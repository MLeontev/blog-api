from collections.abc import AsyncIterator
from typing import Annotated

from fastapi.params import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import session_factory
from app.repositories.category import CategoryRepository
from app.repositories.user import UserRepository
from app.services.auth import AuthService
from app.services.category import CategoryService


async def get_db() -> AsyncIterator[AsyncSession]:
    async with session_factory() as session:
        yield session


def get_category_service(
    session: Annotated[AsyncSession, Depends(get_db)],
) -> CategoryService:
    repository = CategoryRepository(session)
    return CategoryService(repository)


def get_user_service(
    session: Annotated[AsyncSession, Depends(get_db)],
) -> AuthService:
    repository = UserRepository(session)
    return AuthService(repository)
