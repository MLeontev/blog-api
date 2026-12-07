from app.models import Article, ArticleStatus
from app.repositories.article import ArticleRepository
from app.repositories.category import CategoryRepository
from app.schemas.article import ArticleCreate, ArticleUpdate


class CategoryNotFoundError(Exception):
    pass


class ArticleNotFoundError(Exception):
    pass


class ArticleService:
    def __init__(
        self,
        article_repository: ArticleRepository,
        category_repository: CategoryRepository,
    ) -> None:
        self.article_repository = article_repository
        self.category_repository = category_repository

    async def create_draft(
        self, data: ArticleCreate, author_id: int
    ) -> Article:
        category = await self.category_repository.get_by_id(data.category_id)
        if category is None:
            raise CategoryNotFoundError()

        return await self.article_repository.create_draft(
            title=data.title,
            content=data.content,
            category_id=data.category_id,
            author_id=author_id,
        )

    async def publish(self, article_id: int, author_id: int) -> Article:
        article = await self.article_repository.publish(article_id, author_id)
        if article is None:
            raise ArticleNotFoundError()

        return article

    async def get_published(
        self, category_id: int | None, limit: int, offset: int
    ) -> tuple[list[Article], int]:
        return await self.article_repository.get_published(
            category_id, limit, offset
        )

    async def get_mine(
        self,
        author_id: int,
        article_status: ArticleStatus | None,
        category_id: int | None,
        limit: int,
        offset: int,
    ) -> tuple[list[Article], int]:
        return await self.article_repository.get_mine(
            author_id, article_status, category_id, limit, offset
        )

    async def get_by_id(
        self, article_id: int, viewer_id: int | None
    ) -> Article:
        article = await self.article_repository.get_by_id(
            article_id, viewer_id
        )

        if article is None:
            raise ArticleNotFoundError()

        return article

    async def delete(self, article_id: int, author_id: int) -> None:
        deleted = await self.article_repository.delete(article_id, author_id)
        if not deleted:
            raise ArticleNotFoundError()

    async def update(
        self, article_id: int, author_id: int, data: ArticleUpdate
    ):
        if data.category_id is not None:
            category = await self.category_repository.get_by_id(
                data.category_id
            )
            if category is None:
                raise CategoryNotFoundError()

        article = await self.article_repository.update(
            article_id, author_id, data.model_dump(exclude_unset=True)
        )
        if article is None:
            raise ArticleNotFoundError()

        return article
