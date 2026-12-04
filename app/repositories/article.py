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
        self.session.commit()

        return article
