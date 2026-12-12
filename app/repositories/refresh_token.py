from datetime import datetime

from sqlalchemy import func, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import RefreshToken


class RefreshTokenRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(
        self, user_id: int, token_hash: str, expires_at: datetime
    ) -> None:
        self.session.add(
            RefreshToken(
                user_id=user_id,
                token_hash=token_hash,
                expires_at=expires_at,
            )
        )
        await self.session.commit()

    async def refresh(
        self,
        old_token_hash: str,
        new_token_hash: str,
        new_expires_at: datetime,
    ) -> int | None:
        # Атомарно проверяем и обновляем хеш refresh-токена,
        # чтобы его можно было обменять только один раз
        statement = (
            update(RefreshToken)
            .where(
                RefreshToken.token_hash == old_token_hash,
                RefreshToken.expires_at > func.now(),
            )
            .values(
                token_hash=new_token_hash,
                expires_at=new_expires_at,
            )
            .returning(RefreshToken.user_id)
        )

        async with self.session.begin():
            return await self.session.scalar(statement)
