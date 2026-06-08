from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class RentRequest(BaseModel):
    book_id: str
    days: int = Field(ge=1, le=30)


class RentalResponse(BaseModel):
    id: str
    user_id: str
    user_name: Optional[str] = None
    book_id: str
    book_title: Optional[str] = None
    status: str
    rented_at: datetime
    due_at: datetime
    returned_at: Optional[datetime] = None
    fine: float = 0.0
    fine_paid: Optional[bool] = False


class RentalListResponse(BaseModel):
    items: list[RentalResponse]


class FinePaymentResponse(BaseModel):
    id: str
    rental_id: str
    amount: float
    paid_by: str
    paid_at: datetime
    notes: Optional[str] = None
    fine_paid: bool = False


class PayFineRequest(BaseModel):
    notes: str = ""


class RentalCheckResponse(BaseModel):
    can_rent: bool
    active_count: int
    max_active: int = 3
    has_overdue: bool
    unpaid_fines: float
    reason: str = ""
