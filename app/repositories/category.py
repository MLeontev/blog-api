from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Category


class CategoryRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_all(self) -> list[Category]:
        statement = select(Category).order_by(Category.id)
        result = await self.session.scalars(statement)
        return list(result.all())

    async def get_by_id(self, category_id: int) -> Category | None:
        return await self.session.get(Category, category_id)
