from fastapi import APIRouter, Depends, HTTPException, status

from book_service.schemas import (
    BookCreate,
    BookListResponse,
    BookResponse,
    BookUpdate,
)
from book_service.service import (
    create_book,
    delete_book,
    get_book,
    get_book_categories,
    list_books,
    update_book,
)
from shared.auth import get_current_user, require_role
from shared.config import settings
from shared.database import BookRentalModelBase, create_engine

router = APIRouter(prefix="/books", tags=["books"])


async def init_db():
    from book_service.models import Book, BookCategory, Category
    engine = create_engine(str(settings.books_db_path))
    async with engine.begin() as conn:
        await conn.exec_driver_sql("PRAGMA journal_mode=WAL")
        await conn.exec_driver_sql("PRAGMA foreign_keys=ON")
        await conn.run_sync(lambda sync_conn: BookRentalModelBase.metadata.create_all(
            sync_conn, tables=[Book.__table__, Category.__table__, BookCategory.__table__], checkfirst=True
        ))
    await engine.dispose()


@router.get("", response_model=BookListResponse)
async def list_books_endpoint(
    search: str | None = None,
    author: str | None = None,
    category: str | None = None,
    available: bool | None = None,
    isbn: str | None = None,
    page: int = 1,
    per_page: int = 20,
):
    books, total = await list_books(search, author, category, available, isbn, page, per_page)

    items = []
    for book in books:
        cats = await get_book_categories(book.id)
        items.append(
            BookResponse(
                id=book.id,
                title=book.title,
                author=book.author,
                isbn=book.isbn,
                cover_url=book.cover_url,
                description=book.description,
                total_copies=book.total_copies,
                available_copies=book.available_copies,
                categories=cats,
                created_at=book.created_at,
                updated_at=book.updated_at,
            )
        )

    return BookListResponse(items=items, total=total, page=page, per_page=per_page)


@router.get("/{book_id}", response_model=BookResponse)
async def get_book_endpoint(book_id: str):
    book = await get_book(book_id)
    if not book:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")
    cats = await get_book_categories(book.id)
    return BookResponse(
        id=book.id,
        title=book.title,
        author=book.author,
        isbn=book.isbn,
        cover_url=book.cover_url,
        description=book.description,
        total_copies=book.total_copies,
        available_copies=book.available_copies,
        categories=cats,
        created_at=book.created_at,
        updated_at=book.updated_at,
    )


@router.post("", response_model=BookResponse, status_code=status.HTTP_201_CREATED)
async def create_book_endpoint(body: BookCreate, user=Depends(require_role("staff"))):
    try:
        book = await create_book(body.model_dump(), user_id=user["id"])
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    cats = await get_book_categories(book.id)
    return BookResponse(
        id=book.id,
        title=book.title,
        author=book.author,
        isbn=book.isbn,
        cover_url=book.cover_url,
        description=book.description,
        total_copies=book.total_copies,
        available_copies=book.available_copies,
        categories=cats,
        created_at=book.created_at,
        updated_at=book.updated_at,
    )


@router.put("/{book_id}", response_model=BookResponse)
async def update_book_endpoint(
    book_id: str, body: BookUpdate, user=Depends(require_role("staff"))
):
    try:
        book = await update_book(book_id, body.model_dump(exclude_unset=True))
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    if not book:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")
    cats = await get_book_categories(book.id)
    return BookResponse(
        id=book.id,
        title=book.title,
        author=book.author,
        isbn=book.isbn,
        cover_url=book.cover_url,
        description=book.description,
        total_copies=book.total_copies,
        available_copies=book.available_copies,
        categories=cats,
        created_at=book.created_at,
        updated_at=book.updated_at,
    )


@router.delete("/{book_id}")
async def delete_book_endpoint(book_id: str, user=Depends(require_role("staff"))):
    title = await delete_book(book_id)
    if title is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")
    return {"message": f"{title} deleted"}
