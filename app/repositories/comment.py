from sqlalchemy import delete, func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Article, ArticleStatus, Comment


class CommentRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(
        self, article_id: int, author_id: int, content: str
    ) -> Comment | None:
        statement = (
            select(Article.id)
            .where(
                Article.id == article_id,
                Article.status == ArticleStatus.PUBLISHED,
            )
            # Блокируем статью,
            # чтобы ее не удалили до вставки комментария
            .with_for_update(read=True)
        )

        article_id = await self.session.scalar(statement)
        if article_id is None:
            return None

        comment = Comment(
            article_id=article_id,
            author_id=author_id,
            content=content,
        )

        self.session.add(comment)
        await self.session.commit()
        return comment

    async def get_by_article(
        self,
        article_id: int,
        author_id: int | None,
        limit: int,
        offset: int,
    ) -> tuple[list[Comment], int]:
        filters = [Comment.article_id == article_id]

        if author_id is not None:
            filters.append(Comment.author_id == author_id)

        count_statement = (
            select(func.count()).select_from(Comment).where(*filters)
        )
        total_items = await self.session.scalar(count_statement) or 0
        if offset >= total_items:
            return [], total_items

        statement = (
            select(Comment)
            .where(*filters)
            .order_by(Comment.created_at.asc(), Comment.id.asc())
            .offset(offset)
            .limit(limit)
        )

        result = await self.session.scalars(statement)
        return list(result.all()), total_items

    async def delete(self, comment_id: int, author_id: int) -> bool:
        statement = (
            delete(Comment)
            .where(
                Comment.id == comment_id,
                Comment.author_id == author_id,
            )
            .returning(Comment.id)
        )

        deleted_id = await self.session.scalar(statement)
        if deleted_id is None:
            return False

        await self.session.commit()
        return True

    async def update(
        self, comment_id: int, author_id: int, content: str
    ) -> Comment | None:
        statement = (
            update(Comment)
            .where(Comment.id == comment_id, Comment.author_id == author_id)
            .values(content=content)
            .returning(Comment)
        )

        comment = await self.session.scalar(statement)
        if comment is None:
            return None

        await self.session.commit()
        return comment
