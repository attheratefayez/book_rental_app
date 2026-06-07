import uuid

from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Index, Integer, String, Text
from sqlalchemy.sql import func, text

from shared.database import BookRentalModelBase


class Book(BookRentalModelBase):
    __tablename__ = "books"

    __table_args__ = (
        Index("ix_books_isbn_active", "isbn", unique=True, sqlite_where=text("is_active = 1")),
    )

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    title = Column(String(255), nullable=False, index=True)
    author = Column(String(255), nullable=False, index=True)
    isbn = Column(String(20), nullable=True)
    description = Column(Text, nullable=True)
    total_copies = Column(Integer, nullable=False, default=1)
    available_copies = Column(Integer, nullable=False, default=1)
    cover_url = Column(Text, nullable=True)
    version = Column(Integer, nullable=False, default=1)
    is_active = Column(Boolean, default=True)
    created_by = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class Category(BookRentalModelBase):
    __tablename__ = "categories"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(100), unique=True, nullable=False)


class BookCategory(BookRentalModelBase):
    __tablename__ = "book_categories"

    book_id = Column(String, ForeignKey("books.id"), primary_key=True)
    category_id = Column(String, ForeignKey("categories.id"), primary_key=True)
