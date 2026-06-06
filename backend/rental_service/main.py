from contextlib import asynccontextmanager

from fastapi import FastAPI

from rental_service.api import router
from shared.config import settings
from shared.database import BookRentalModelBase, create_engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    engine = create_engine(str(settings.rentals_db_path))
    async with engine.begin() as conn:
        await conn.exec_driver_sql("PRAGMA journal_mode=WAL")
        await conn.exec_driver_sql("PRAGMA foreign_keys=ON")
        await conn.run_sync(BookRentalModelBase.metadata.create_all)
    yield


app = FastAPI(title="Rental Service", version="0.1.0", lifespan=lifespan)
app.include_router(router)
