from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class BookCreate(BaseModel):
    title: str
    author: str
    isbn: Optional[str] = None
    description: Optional[str] = None
    cover_url: Optional[str] = None
    total_copies: int = 1
    categories: list[str] = []


class BookUpdate(BaseModel):
    title: Optional[str] = None
    author: Optional[str] = None
    isbn: Optional[str] = None
    description: Optional[str] = None
    cover_url: Optional[str] = None
    total_copies: Optional[int] = None
    available_copies: Optional[int] = None
    categories: Optional[list[str]] = None


class BookResponse(BaseModel):
    id: str
    title: str
    author: str
    isbn: Optional[str] = None
    description: Optional[str] = None
    cover_url: Optional[str] = None
    total_copies: int
    available_copies: int
    categories: list[str] = []
    created_at: datetime
    updated_at: Optional[datetime] = None


class BookListResponse(BaseModel):
    items: list[BookResponse]
    total: int
    page: int
    per_page: int
