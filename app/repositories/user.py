from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import User


class UserRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(
        self, login: str, first_name: str, last_name: str, password_hash: str
    ) -> User | None:
        statement = (
            insert(User)
            .values(
                login=login,
                first_name=first_name,
                last_name=last_name,
                password_hash=password_hash,
            )
            .on_conflict_do_nothing(index_elements=[User.login])
            .returning(User)
        )

        user = await self.session.scalar(statement)

        if user is not None:
            await self.session.commit()

        return user

    async def get_by_login(self, login: str) -> User | None:
        return await self.session.scalar(
            select(User).where(User.login == login)
        )

    async def get_by_id(self, user_id: int) -> User | None:
        return await self.session.get(User, user_id)
