from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.dependencies import get_category_service
from app.schemas.category import CategoryRead
from app.services.category import CategoryService

router = APIRouter(prefix="/categories", tags=["Categories"])


@router.get("", summary="Получить категории")
async def list_categories(
    service: Annotated[CategoryService, Depends(get_category_service)],
) -> list[CategoryRead]:
    categories = await service.list_categories()
    return [CategoryRead.model_validate(category) for category in categories]
