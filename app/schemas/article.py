from datetime import datetime
from typing import Annotated, Self

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    model_validator,
)

from app.models import ArticleStatus

ArticleTitle = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=255),
]


class ArticleCreate(BaseModel):
    title: ArticleTitle
    content: str = Field(pattern=r"\S")
    category_id: int = Field(gt=0)


class ArticleRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    content: str
    author_id: int
    category_id: int
    status: ArticleStatus
    created_at: datetime
    published_at: datetime | None


class ArticlePage(BaseModel):
    items: list[ArticleRead]
    page: int
    page_size: int
    total_items: int
    total_pages: int


class ArticleUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: ArticleTitle | None = None
    content: str | None = Field(default=None, pattern=r"\S")
    category_id: int | None = Field(default=None, gt=0)

    @model_validator(mode="after")
    def validate_changes(self) -> Self:
        # Для PATCH-запроса различаем пропущенное поле
        # и явно переданное null-значение
        if not self.model_fields_set:
            raise ValueError("Укажите хотя бы одно поле для обновления")
        if any(
            getattr(self, field) is None for field in self.model_fields_set
        ):
            raise ValueError("Поля статьи не могут быть null")
        return self
