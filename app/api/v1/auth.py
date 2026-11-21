from typing import Annotated

from fastapi import APIRouter, HTTPException, status
from fastapi.params import Depends

from app.api.dependencies import get_db, get_user_service
from app.schemas.user import UserCreate, UserRead
from app.services.auth import AuthService, LoginAlreadyTakenError

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(
    data: UserCreate,
    service: Annotated[AuthService, Depends(get_user_service)],
) -> UserRead:
    try:
        user = await service.register(data)
    except LoginAlreadyTakenError as ex:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Пользователь с таким логином уже зарегистрирован",
        ) from ex

    return UserRead.model_validate(user)
