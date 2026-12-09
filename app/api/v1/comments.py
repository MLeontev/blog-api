from math import ceil
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status

from app.api.dependencies import get_comment_service, get_current_user
from app.models import User
from app.schemas.comment import CommentPage, CommentRead, CommentWrite
from app.services.article import ArticleNotFoundError
from app.services.comment import CommentNotFoundError, CommentService

router = APIRouter(tags=["Comments"])


@router.get(
    "/articles/{article_id}/comments",
    summary="Получить комментарии к статье",
)
async def get_article_comments(
    article_id: int,
    service: Annotated[CommentService, Depends(get_comment_service)],
    author_id: Annotated[int | None, Query(gt=0)] = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> CommentPage:
    try:
        comments, total_items = await service.get_by_article(
            article_id=article_id,
            author_id=author_id,
            limit=page_size,
            offset=(page - 1) * page_size,
        )
    except ArticleNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Статья не найдена",
        )

    return CommentPage(
        items=[CommentRead.model_validate(comment) for comment in comments],
        page=page,
        page_size=page_size,
        total_items=total_items,
        total_pages=ceil(total_items / page_size),
    )


@router.post(
    "/articles/{article_id}/comments",
    status_code=status.HTTP_201_CREATED,
    summary="Добавить комментарий к статье",
)
async def create_comment(
    article_id: int,
    data: CommentWrite,
    user: Annotated[User, Depends(get_current_user)],
    service: Annotated[CommentService, Depends(get_comment_service)],
) -> CommentRead:
    try:
        comment = await service.create(article_id, user.id, data)
    except ArticleNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Статья не найдена",
        )

    return CommentRead.model_validate(comment)


@router.patch("/comments/{comment_id}", summary="Изменить текст комментария")
async def update_comment(
    comment_id: int,
    data: CommentWrite,
    user: Annotated[User, Depends(get_current_user)],
    service: Annotated[CommentService, Depends(get_comment_service)],
) -> CommentRead:
    try:
        comment = await service.update(comment_id, user.id, data)
    except CommentNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Комментарий не найден",
        )

    return CommentRead.model_validate(comment)


@router.delete(
    "/comments/{comment_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Удалить комментарий",
)
async def delete_comment(
    comment_id: int,
    user: Annotated[User, Depends(get_current_user)],
    service: Annotated[CommentService, Depends(get_comment_service)],
) -> Response:
    try:
        await service.delete(comment_id, user.id)
    except CommentNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Комментарий не найден",
        )

    return Response(status_code=status.HTTP_204_NO_CONTENT)
