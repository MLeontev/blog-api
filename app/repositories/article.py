from datetime import UTC, datetime

from sqlalchemy import ColumnElement, delete, func, or_, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Article, ArticleStatus


class ArticleRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create_draft(
        self,
        title: str,
        content: str,
        category_id: int,
        author_id: int,
    ) -> Article:
        article = Article(
            title=title,
            content=content,
            category_id=category_id,
            author_id=author_id,
            status=ArticleStatus.DRAFT,
        )

        self.session.add(article)
        await self.session.commit()

        return article

    async def publish(self, article_id: int, author_id: int) -> Article | None:
        statement = (
            select(Article)
            .where(Article.id == article_id, Article.author_id == author_id)
            # Блокируем статью, чтобы при одновременной публикации
            # только первый запрос сохранил дату
            .with_for_update()
        )
        article: Article | None = await self.session.scalar(statement)
        if article is None:
            return None

        if article.status == ArticleStatus.PUBLISHED:
            return article

        article.status = ArticleStatus.PUBLISHED
        article.published_at = datetime.now(UTC)

        await self.session.commit()
        return article

    async def get_published(
        self, category_id: int | None, limit: int, offset: int
    ) -> tuple[list[Article], int]:
        filters = [Article.status == ArticleStatus.PUBLISHED]

        if category_id is not None:
            filters.append(Article.category_id == category_id)

        return await self._get_page(
            filters, Article.published_at.desc().nulls_last(), limit, offset
        )

    async def get_mine(
        self,
        author_id: int,
        article_status: ArticleStatus | None,
        category_id: int | None,
        limit: int,
        offset: int,
    ) -> tuple[list[Article], int]:
        filters = [Article.author_id == author_id]

        if article_status is not None:
            filters.append(Article.status == article_status)

        if category_id is not None:
            filters.append(Article.category_id == category_id)

        return await self._get_page(
            filters, Article.created_at.desc(), limit, offset
        )

    async def get_by_id(
        self, article_id: int, viewer_id: int | None
    ) -> Article | None:
        visible = Article.status == ArticleStatus.PUBLISHED

        if viewer_id is not None:
            visible = or_(visible, Article.author_id == viewer_id)

        statement = select(Article).where(Article.id == article_id, visible)
        return await self.session.scalar(statement)

    async def delete(self, article_id: int, author_id: int) -> bool:
        statement = (
            delete(Article)
            .where(Article.id == article_id, Article.author_id == author_id)
            .returning(Article.id)
        )

        deleted_id = await self.session.scalar(statement)
        if deleted_id is None:
            return False

        await self.session.commit()
        return True

    async def _get_page(
        self,
        filters: list[ColumnElement[bool]],
        sort_by: ColumnElement[datetime] | ColumnElement[datetime | None],
        limit: int,
        offset: int,
    ) -> tuple[list[Article], int]:
        count_statement = (
            select(func.count()).select_from(Article).where(*filters)
        )
        total_items = await self.session.scalar(count_statement) or 0
        if offset >= total_items:
            return [], total_items
        statement = (
            select(Article)
            .where(*filters)
            .order_by(sort_by, Article.id.desc())
            .offset(offset)
            .limit(limit)
        )

        result = await self.session.scalars(statement)
        return list(result.all()), total_items

    async def update(
        self, article_id: int, author_id: int, changes: dict[str, str | int]
    ) -> Article | None:
        statement = (
            update(Article)
            .where(Article.id == article_id, Article.author_id == author_id)
            .values(changes)
            .returning(Article)
        )

        article = await self.session.scalar(statement)
        if article is None:
            return None

        await self.session.commit()
        return article
