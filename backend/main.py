from pathlib import Path
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from auth_service.api import auth_router, init_db as init_auth_db
from book_service.api import router as book_router, init_db as init_books_db
from rental_service.api import router as rental_router, init_db as init_rentals_db
from staff_service.api import router as staff_router
from users_service.api import router as users_router
from config_service.api import router as config_router


@asynccontextmanager
async def book_rental_lifespan(app: FastAPI):
    await init_auth_db()
    await init_books_db()
    await init_rentals_db()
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
app.include_router(router=users_router)
app.include_router(router=config_router)


UPLOAD_DIR = Path(__file__).parent / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=str(UPLOAD_DIR)), name="uploads")


@app.get("/")
def root():
    return {"message": "Book Rental API"}
