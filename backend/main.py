from contextlib import asynccontextmanager
from fastapi import FastAPI

from auth_service.api import auth_router
from auth_service.models import User, VerificationToken
from book_service.api import router as book_router
from book_service.models import Book, Category, BookCategory
from rental_service.api import router as rental_router
from rental_service.models import Rental
from staff_service.api import router as staff_router
from shared.database import create_engine, BookRentalModelBase
from shared.config import settings


@asynccontextmanager
async def book_rental_lifespan(app: FastAPI):
    db_configs = [
        (settings.auth_db_path, [User.__table__, VerificationToken.__table__]),
        (settings.books_db_path, [Book.__table__, Category.__table__, BookCategory.__table__]),
        (settings.rentals_db_path, [Rental.__table__]),
    ]
    for db_path, tables in db_configs:
        engine = create_engine(str(db_path))
        async with engine.begin() as conn:
            await conn.exec_driver_sql("PRAGMA journal_mode=WAL")
            await conn.run_sync(lambda sync_conn: BookRentalModelBase.metadata.create_all(
                sync_conn, tables=tables, checkfirst=True
            ))
        await engine.dispose()
    yield

app = FastAPI(
    title="Book Rental App (BackEnd: FastAPI)",
    summary="Book Rental Application's backend, built with FastAPI.",
    version="0.1.0",
    lifespan=book_rental_lifespan,
)
app.include_router(router=auth_router)
app.include_router(router=book_router)
app.include_router(router=rental_router)
app.include_router(router=staff_router)


@app.get("/")
def root():
    return {"message": "Book Rental API"}
