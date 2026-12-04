from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from app.api.dependencies import get_article_service, get_current_user
from app.models import User
from app.schemas.article import ArticleCreate, ArticleRead
from app.services.article import ArticleService, CategoryNotFoundError

router = APIRouter(prefix="/articles", tags=["Articles"])


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_article(
    data: ArticleCreate,
    user: Annotated[User, Depends(get_current_user)],
    service: Annotated[ArticleService, Depends(get_article_service)],
) -> ArticleRead:
    try:
        article = await service.create_draft(data, author_id=user.id)
    except CategoryNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Категория не найдена",
        )

    return ArticleRead.model_validate(article)
