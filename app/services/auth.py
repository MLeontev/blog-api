from datetime import UTC, datetime
from secrets import token_urlsafe

from fastapi.concurrency import run_in_threadpool
from pwdlib import PasswordHash

from app.core.tokens import (
    REFRESH_TOKEN_TTL,
    create_access_token,
    get_user_id_from_token,
    hash_refresh_token,
)
from app.models import User
from app.repositories.refresh_token import RefreshTokenRepository
from app.repositories.user import UserRepository
from app.schemas.user import (
    ChangePasswordRequest,
    LoginRequest,
    TokenPair,
    UserCreate,
)

password_hasher = PasswordHash.recommended()


class LoginAlreadyTakenError(Exception):
    pass


class InvalidCredentialsError(Exception):
    pass


class InvalidRefreshTokenError(Exception):
    pass


class InvalidOldPasswordError(Exception):
    pass


class AuthService:
    def __init__(
        self,
        user_repository: UserRepository,
        refresh_token_repository: RefreshTokenRepository,
    ):
        self.user_repository = user_repository
        self.refresh_token_repository = refresh_token_repository

    async def register(self, data: UserCreate) -> User:
        password_hash = await run_in_threadpool(
            password_hasher.hash, data.password.get_secret_value()
        )

        user = await self.user_repository.create(
            login=data.login,
            first_name=data.first_name,
            last_name=data.last_name,
            password_hash=password_hash,
        )

        if user is None:
            raise LoginAlreadyTakenError()

        return user

    async def login(self, data: LoginRequest) -> TokenPair:
        user = await self.user_repository.get_by_login_for_update(data.login)
        if user is None:
            raise InvalidCredentialsError()

        password_valid = await run_in_threadpool(
            password_hasher.verify,
            data.password.get_secret_value(),
            user.password_hash,
        )
        if not password_valid:
            raise InvalidCredentialsError()

        access_token = create_access_token(user.id)
        refresh_token = token_urlsafe(32)

        await self.refresh_token_repository.create(
            user_id=user.id,
            token_hash=hash_refresh_token(refresh_token),
            expires_at=datetime.now(UTC) + REFRESH_TOKEN_TTL,
        )

        return TokenPair(
            access_token=access_token, refresh_token=refresh_token
        )

    async def refresh(self, token: str) -> TokenPair:
        new_refresh_token = token_urlsafe(32)

        user_id = await self.refresh_token_repository.refresh(
            old_token_hash=hash_refresh_token(token),
            new_token_hash=hash_refresh_token(new_refresh_token),
            new_expires_at=datetime.now(UTC) + REFRESH_TOKEN_TTL,
        )
        if user_id is None:
            raise InvalidRefreshTokenError()

        return TokenPair(
            access_token=create_access_token(user_id),
            refresh_token=new_refresh_token,
        )

    async def get_user_by_token(self, token: str) -> User | None:
        user_id = get_user_id_from_token(token)
        if user_id is None:
            return None
        return await self.user_repository.get_by_id(user_id)

    async def change_password(
        self, user: User, data: ChangePasswordRequest
    ) -> None:
        old_password_hash = user.password_hash
        password_valid = await run_in_threadpool(
            password_hasher.verify,
            data.old_password.get_secret_value(),
            old_password_hash,
        )
        if not password_valid:
            raise InvalidOldPasswordError()

        new_password_hash = await run_in_threadpool(
            password_hasher.hash, data.new_password.get_secret_value()
        )

        changed = await self.user_repository.change_password_and_revoke_tokens(
            user_id=user.id,
            old_password_hash=old_password_hash,
            new_password_hash=new_password_hash,
        )
        if not changed:
            raise InvalidOldPasswordError()
