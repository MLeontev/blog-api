from sqlalchemy import delete, select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import RefreshToken, User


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
            # При занятом логине БД пропустит вставку
            # scalar() при этом вернет None
            .on_conflict_do_nothing(index_elements=[User.login])
            .returning(User)
        )

        user = await self.session.scalar(statement)

        if user is not None:
            await self.session.commit()

        return user

    async def get_by_login_for_update(self, login: str) -> User | None:
        # Вход и смена пароля блокируют одну строку пользователя
        # Смена пароля отзовет refresh-токен,
        # если запрос на логин уже сохранил его
        statement = select(User).where(User.login == login).with_for_update()
        return await self.session.scalar(statement)

    async def get_by_id(self, user_id: int) -> User | None:
        return await self.session.get(User, user_id)

    async def change_password_and_revoke_tokens(
        self,
        user_id: int,
        old_password_hash: str,
        new_password_hash: str,
    ) -> bool:
        # Обновляем пароль, если в базе все еще тот хеш,
        # по которому проверяли старый пароль из запроса
        statement = (
            update(User)
            .where(User.id == user_id, User.password_hash == old_password_hash)
            .values(password_hash=new_password_hash)
            .returning(User.id)
        )

        if await self.session.scalar(statement) is None:
            return False

        await self.session.execute(
            delete(RefreshToken).where(RefreshToken.user_id == user_id)
        )

        await self.session.commit()
        return True
