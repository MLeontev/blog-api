from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class CommentCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    content: str = Field(min_length=1)


class CommentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    content: str
    article_id: int
    author_id: int
    created_at: datetime


class CommentPage(BaseModel):
    items: list[CommentRead]
    page: int
    page_size: int
    total_items: int
    total_pages: int
