from fastapi.concurrency import run_in_threadpool
from pwdlib import PasswordHash

from app.models import User
from app.repositories.user import UserRepository
from app.schemas.user import UserCreate

password_hasher = PasswordHash.recommended()


class LoginAlreadyTakenError(Exception):
    pass


class AuthService:
    def __init__(self, repository: UserRepository):
        self.repository = repository

    async def register(self, data: UserCreate) -> User:
        password_hash = await run_in_threadpool(
            password_hasher.hash, data.password.get_secret_value()
        )

        user = await self.repository.create(
            login=data.login,
            first_name=data.first_name,
            last_name=data.last_name,
            password_hash=password_hash,
        )

        if user is None:
            raise LoginAlreadyTakenError()

        return user
