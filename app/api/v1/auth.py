from typing import Annotated

from fastapi import APIRouter, HTTPException, status
from fastapi.params import Depends

from app.api.dependencies import get_user_service
from app.schemas.user import AccessToken, LoginRequest, UserCreate, UserRead
from app.services.auth import (
    AuthService,
    InvalidCredentialsError,
    LoginAlreadyTakenError,
)

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/register", status_code=status.HTTP_201_CREATED)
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


@router.post("/login")
async def login(
    data: LoginRequest,
    service: Annotated[AuthService, Depends(get_user_service)],
) -> AccessToken:
    try:
        token = await service.login(data)
    except InvalidCredentialsError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверный логин или пароль",
        )

    return AccessToken(access_token=token)
