from math import ceil
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status

from app.api.dependencies import (
    get_article_service,
    get_current_user,
    get_optional_current_user,
)
from app.models import ArticleStatus, User
from app.schemas.article import (
    ArticleCreate,
    ArticlePage,
    ArticleRead,
    ArticleUpdate,
)
from app.services.article import (
    ArticleNotFoundError,
    ArticleService,
    CategoryNotFoundError,
)

router = APIRouter(prefix="/articles", tags=["Articles"])


@router.get("", summary="Получить опубликованные статьи")
async def get_published(
    service: Annotated[ArticleService, Depends(get_article_service)],
    category_id: Annotated[int | None, Query(gt=0)] = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> ArticlePage:
    articles, total_items = await service.get_published(
        category_id=category_id,
        limit=page_size,
        offset=(page - 1) * page_size,
    )
    return ArticlePage(
        items=[ArticleRead.model_validate(article) for article in articles],
        page=page,
        page_size=page_size,
        total_items=total_items,
        total_pages=ceil(total_items / page_size),
    )


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    summary="Создать черновик статьи",
)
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


@router.get("/mine", summary="Получить свои статьи")
async def get_mine(
    user: Annotated[User, Depends(get_current_user)],
    service: Annotated[ArticleService, Depends(get_article_service)],
    category_id: Annotated[int | None, Query(gt=0)] = None,
    article_status: Annotated[
        ArticleStatus | None, Query(alias="status")
    ] = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> ArticlePage:
    articles, total_items = await service.get_mine(
        author_id=user.id,
        article_status=article_status,
        category_id=category_id,
        limit=page_size,
        offset=(page - 1) * page_size,
    )
    return ArticlePage(
        items=[ArticleRead.model_validate(article) for article in articles],
        page=page,
        page_size=page_size,
        total_items=total_items,
        total_pages=ceil(total_items / page_size),
    )


@router.get(
    "/{article_id}",
    summary="Получить статью по Id",
    openapi_extra={"security": [{}]},
)
async def get_article(
    article_id: int,
    user: Annotated[User | None, Depends(get_optional_current_user)],
    service: Annotated[ArticleService, Depends(get_article_service)],
) -> ArticleRead:
    viewer_id = user.id if user is not None else None
    try:
        article = await service.get_by_id(article_id, viewer_id)
    except ArticleNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Статья не найдена",
        )

    return ArticleRead.model_validate(article)


@router.patch("/{article_id}", summary="Изменить статью")
async def update_article(
    article_id: int,
    data: ArticleUpdate,
    user: Annotated[User, Depends(get_current_user)],
    service: Annotated[ArticleService, Depends(get_article_service)],
) -> ArticleRead:
    try:
        article = await service.update(article_id, user.id, data)
    except ArticleNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Статья не найдена",
        )
    except CategoryNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Категория не найдена",
        )

    return ArticleRead.model_validate(article)


@router.post("/{article_id}/publish", summary="Опубликовать статью")
async def publish_article(
    article_id: int,
    user: Annotated[User, Depends(get_current_user)],
    service: Annotated[ArticleService, Depends(get_article_service)],
) -> ArticleRead:
    try:
        article = await service.publish(article_id, user.id)
    except ArticleNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Статья не найдена",
        )

    return ArticleRead.model_validate(article)


@router.delete(
    "/{article_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Удалить статью",
)
async def delete_article(
    article_id: int,
    user: Annotated[User, Depends(get_current_user)],
    service: Annotated[ArticleService, Depends(get_article_service)],
) -> Response:
    try:
        await service.delete(article_id, user.id)
    except ArticleNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Статья не найдена",
        )

    return Response(status_code=status.HTTP_204_NO_CONTENT)
