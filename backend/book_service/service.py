from sqlalchemy import func, or_, select
from sqlalchemy.exc import IntegrityError

from shared.config import settings
from shared.database import create_async_session_factory, create_engine
from book_service.models import Book, BookCategory, Category

engine = create_engine(str(settings.books_db_path))
async_session_factory = create_async_session_factory(engine)


async def list_books(
    search: str | None = None,
    author: str | None = None,
    category: str | None = None,
    available: bool | None = None,
    isbn: str | None = None,
    page: int = 1,
    per_page: int = 20,
):
    async with async_session_factory() as session:
        query = select(Book).where(Book.is_active == True)

        if search:
            query = query.where(
                or_(
                    Book.title.ilike(f"%{search}%"),
                    Book.author.ilike(f"%{search}%"),
                )
            )
        if author:
            query = query.where(Book.author.ilike(f"%{author}%"))
        if category:
            query = query.join(BookCategory).join(Category).where(Category.name == category)
        if available:
            query = query.where(Book.available_copies > 0)
        if isbn:
            query = query.where(Book.isbn == isbn)

        total = await session.scalar(
            select(func.count()).select_from(query.subquery())
        )

        query = query.offset((page - 1) * per_page).limit(per_page)
        result = await session.execute(query)
        books = result.scalars().all()

        return books, total or 0


async def get_book(book_id: str):
    async with async_session_factory() as session:
        result = await session.execute(
            select(Book).where(Book.id == book_id, Book.is_active == True)
        )
        return result.scalar_one_or_none()


async def get_book_categories(book_id: str) -> list[str]:
    async with async_session_factory() as session:
        result = await session.execute(
            select(Category.name)
            .join(BookCategory)
            .where(BookCategory.book_id == book_id)
        )
        return list(result.scalars().all())


async def create_book(data: dict, user_id: str):
    async with async_session_factory() as session:
        category_names = data.pop("categories", [])

        isbn = data.get("isbn")
        if isbn:
            dup = await session.execute(select(Book).where(Book.isbn == isbn, Book.is_active == True))
            if dup.scalar_one_or_none():
                raise ValueError(f"A book with ISBN '{isbn}' already exists.")

        book = Book(
            **data,
            available_copies=data["total_copies"],
            created_by=user_id,
        )
        session.add(book)
        await session.flush()

        for cat_name in category_names:
            result = await session.execute(
                select(Category).where(Category.name == cat_name)
            )
            category = result.scalar_one_or_none()
            if not category:
                category = Category(name=cat_name)
                session.add(category)
                await session.flush()
            session.add(BookCategory(book_id=book.id, category_id=category.id))

        await session.commit()
        await session.refresh(book)
        return book


async def update_book(book_id: str, data: dict):
    async with async_session_factory() as session:
        result = await session.execute(
            select(Book).where(Book.id == book_id, Book.is_active == True)
        )
        book = result.scalar_one_or_none()
        if not book:
            return None

        isbn = data.get("isbn")
        if isbn and isbn != book.isbn:
            dup = await session.execute(select(Book).where(Book.isbn == isbn, Book.is_active == True))
            if dup.scalar_one_or_none():
                raise ValueError(f"A book with ISBN '{isbn}' already exists.")

        for key, value in data.items():
            if key != "categories":
                setattr(book, key, value)

        if "available_copies" in data and book.available_copies > book.total_copies:
            book.available_copies = book.total_copies

        if "categories" in data:
            await session.execute(
                BookCategory.__table__.delete().where(BookCategory.book_id == book_id)
            )
            for cat_name in data["categories"]:
                result = await session.execute(
                    select(Category).where(Category.name == cat_name)
                )
                cat = result.scalar_one_or_none()
                if not cat:
                    cat = Category(name=cat_name)
                    session.add(cat)
                    await session.flush()
                session.add(BookCategory(book_id=book.id, category_id=cat.id))

        await session.commit()
        await session.refresh(book)
        return book


async def delete_book(book_id: str) -> str | None:
    async with async_session_factory() as session:
        result = await session.execute(
            select(Book).where(Book.id == book_id, Book.is_active == True)
        )
        book = result.scalar_one_or_none()
        if not book:
            return None
        title = book.title
        book.is_active = False
        await session.commit()
        return title
