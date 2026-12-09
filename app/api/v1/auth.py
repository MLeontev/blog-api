from typing import Annotated

from fastapi import APIRouter, HTTPException, Response, status
from fastapi.params import Depends

from app.api.dependencies import get_current_user, get_user_service
from app.models import User
from app.schemas.user import (
    ChangePasswordRequest,
    LoginRequest,
    RefreshRequest,
    TokenPair,
    UserCreate,
    UserRead,
)
from app.services.auth import (
    AuthService,
    InvalidCredentialsError,
    InvalidOldPasswordError,
    InvalidRefreshTokenError,
    LoginAlreadyTakenError,
)

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post(
    "/register",
    status_code=status.HTTP_201_CREATED,
    summary="Зарегистрировать пользователя",
)
async def register(
    data: UserCreate,
    service: Annotated[AuthService, Depends(get_user_service)],
) -> UserRead:
    try:
        user = await service.register(data)
    except LoginAlreadyTakenError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Пользователь с таким логином уже зарегистрирован",
        )

    return UserRead.model_validate(user)


@router.post("/login", summary="Войти в аккаунт")
async def login(
    data: LoginRequest,
    service: Annotated[AuthService, Depends(get_user_service)],
) -> TokenPair:
    try:
        return await service.login(data)
    except InvalidCredentialsError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверный логин или пароль",
        )


@router.post("/refresh", summary="Обновить токены")
async def refresh(
    data: RefreshRequest,
    service: Annotated[AuthService, Depends(get_user_service)],
) -> TokenPair:
    try:
        return await service.refresh(data.refresh_token)
    except InvalidRefreshTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Недействительный refresh-токен",
        )


@router.post(
    "/change-password",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Сменить пароль",
)
async def change_password(
    data: ChangePasswordRequest,
    user: Annotated[User, Depends(get_current_user)],
    service: Annotated[AuthService, Depends(get_user_service)],
) -> Response:
    try:
        await service.change_password(user, data)
    except InvalidOldPasswordError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Неверный старый пароль",
        )

    return Response(status_code=status.HTTP_204_NO_CONTENT)
