from contextlib import asynccontextmanager
from fastapi import FastAPI

from auth_service.api import auth_router
from shared.database import create_engine, BookRentalModelBase
from shared.config import settings


@asynccontextmanager
async def book_rental_lifespan(app: FastAPI):
    database_engine = create_engine(str(settings.auth_db_path))

    async with database_engine.begin() as conn:
        await conn.run_sync(BookRentalModelBase.metadata.create_all)
        print("App Starting")
    yield
    print("Closing app.")

app = FastAPI(
    title="Book Rental App (BackEnd: FastAPI)",
    summary="Book Rental Application's backend, built with FastAPI.",
    version="0.1.0",
    lifespan=book_rental_lifespan,
)
app.include_router(router=auth_router)


@app.get("/")
def root():
    return {"message": "Book Rental API"}
