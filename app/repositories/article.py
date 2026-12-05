from datetime import UTC, datetime

from sqlalchemy import select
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
