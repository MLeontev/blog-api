from sqlalchemy.dialects.postgresql import insert

from app.core.database import session_factory
from app.models import Category

INITIAL_CATEGORIES = [
    "Технологии",
    "Автомобили",
    "Кулинария",
    "Музыка",
    "Образование",
]


async def seed_categories() -> None:
    async with session_factory.begin() as session:
        statement = (
            insert(Category)
            .values([{"name": name} for name in INITIAL_CATEGORIES])
            # При повторном запуске пропускаем категории, которые уже созданы
            .on_conflict_do_nothing()
        )
        await session.execute(statement)
