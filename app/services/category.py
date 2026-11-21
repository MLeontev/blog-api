from app.models import Category
from app.repositories.category import CategoryRepository


class CategoryService:
    def __init__(self, repository: CategoryRepository) -> None:
        self.repository = repository

    async def list_categories(self) -> list[Category]:
        return await self.repository.get_all()
