from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class RentRequest(BaseModel):
    book_id: str
    days: int = Field(ge=1, le=30)


class RentalResponse(BaseModel):
    id: str
    book_id: str
    book_title: Optional[str] = None
    status: str
    rented_at: datetime
    due_at: datetime
    returned_at: Optional[datetime] = None
    fine: float = 0.0


class RentalListResponse(BaseModel):
    items: list[RentalResponse]
