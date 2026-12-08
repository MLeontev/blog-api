from app.models import Comment
from app.repositories.article import ArticleRepository
from app.repositories.comment import CommentRepository
from app.schemas.comment import CommentWrite
from app.services.article import ArticleNotFoundError


class CommentNotFoundError(Exception):
    pass


class CommentService:
    def __init__(
        self,
        repository: CommentRepository,
        article_repository: ArticleRepository,
    ):
        self.repository = repository
        self.article_repository = article_repository

    async def create(
        self, article_id: int, author_id: int, data: CommentWrite
    ):
        comment = await self.repository.create(
            article_id, author_id, data.content
        )

        if comment is None:
            raise ArticleNotFoundError()

        return comment

    async def get_by_article(
        self,
        article_id: int,
        author_id: int | None,
        limit: int,
        offset: int,
    ) -> tuple[list[Comment], int]:
        article = await self.article_repository.get_by_id(article_id, None)
        if article is None:
            raise ArticleNotFoundError()

        return await self.repository.get_by_article(
            article_id,
            author_id,
            limit,
            offset,
        )

    async def delete(self, comment_id: int, author_id: int) -> None:
        deleted = await self.repository.delete(comment_id, author_id)
        if not deleted:
            raise CommentNotFoundError()

    async def update(
        self, comment_id: int, author_id: int, data: CommentWrite
    ) -> Comment:
        comment = await self.repository.update(
            comment_id, author_id, data.content
        )
        if comment is None:
            raise CommentNotFoundError()

        return comment
