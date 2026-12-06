from datetime import UTC, datetime

from sqlalchemy import func, select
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

        count_statement = (
            select(func.count()).select_from(Article).where(*filters)
        )
        total_items = await self.session.scalar(count_statement) or 0
        if offset >= total_items:
            return [], total_items

        statement = (
            select(Article)
            .where(*filters)
            .order_by(
                Article.published_at.desc().nulls_last(), Article.id.desc()
            )
            .offset(offset)
            .limit(limit)
        )

        result = await self.session.scalars(statement)
        return list(result.all()), total_items
