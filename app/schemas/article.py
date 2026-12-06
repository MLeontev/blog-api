from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models import ArticleStatus


class ArticleCreate(BaseModel):
    title: str = Field(max_length=255, pattern=r"\S")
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
