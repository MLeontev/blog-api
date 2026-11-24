from fastapi.concurrency import run_in_threadpool
from pwdlib import PasswordHash

from app.core.tokens import create_access_token, get_user_id_from_token
from app.models import User
from app.repositories.user import UserRepository
from app.schemas.user import LoginRequest, UserCreate

password_hasher = PasswordHash.recommended()


class LoginAlreadyTakenError(Exception):
    pass


class InvalidCredentialsError(Exception):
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

    async def login(self, data: LoginRequest) -> str:
        user = await self.repository.get_by_login(data.login)
        if user is None:
            raise InvalidCredentialsError()

        password_valid = await run_in_threadpool(
            password_hasher.verify,
            data.password.get_secret_value(),
            user.password_hash,
        )
        if not password_valid:
            raise InvalidCredentialsError()

        return create_access_token(user.id)

    async def get_user_by_token(self, token: str) -> User | None:
        user_id = get_user_id_from_token(token)
        if user_id is None:
            return None
        return await self.repository.get_by_id(user_id)
