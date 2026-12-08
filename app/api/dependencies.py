from collections.abc import AsyncIterator
from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import session_factory
from app.models import User
from app.repositories.article import ArticleRepository
from app.repositories.category import CategoryRepository
from app.repositories.comment import CommentRepository
from app.repositories.refresh_token import RefreshTokenRepository
from app.repositories.user import UserRepository
from app.services.article import ArticleService
from app.services.auth import AuthService
from app.services.category import CategoryService
from app.services.comment import CommentService

bearer_scheme = HTTPBearer()
optional_bearer_scheme = HTTPBearer(auto_error=False)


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
    user_repository = UserRepository(session)
    refresh_token_repository = RefreshTokenRepository(session)
    return AuthService(user_repository, refresh_token_repository)


def get_article_service(
    session: Annotated[AsyncSession, Depends(get_db)],
) -> ArticleService:
    article_repository = ArticleRepository(session)
    category_repository = CategoryRepository(session)
    return ArticleService(article_repository, category_repository)


def get_comment_service(
    session: Annotated[AsyncSession, Depends(get_db)],
) -> CommentService:
    comment_repository = CommentRepository(session)
    article_repository = ArticleRepository(session)
    return CommentService(comment_repository, article_repository)


async def get_current_user(
    credentials: Annotated[
        HTTPAuthorizationCredentials, Depends(bearer_scheme)
    ],
    service: Annotated[AuthService, Depends(get_user_service)],
) -> User:
    user = await service.get_user_by_token(credentials.credentials)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Недействительный access-токен",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user


async def get_optional_current_user(
    credentials: Annotated[
        HTTPAuthorizationCredentials | None, Depends(optional_bearer_scheme)
    ],
    service: Annotated[AuthService, Depends(get_user_service)],
) -> User | None:
    if credentials is None:
        return None

    return await get_current_user(credentials, service)
