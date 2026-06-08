import uuid

from sqlalchemy import Boolean, Column, DateTime, Float, ForeignKey, String, Text
from sqlalchemy.sql import func

from shared.database import BookRentalModelBase


class Rental(BookRentalModelBase):
    __tablename__ = "rentals"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, nullable=False, index=True)
    book_id = Column(String, nullable=False, index=True)
    rented_at = Column(DateTime(timezone=True), server_default=func.now())
    due_at = Column(DateTime(timezone=True), nullable=False)
    returned_at = Column(DateTime(timezone=True), nullable=True)
    status = Column(String(20), nullable=False, default="active")
    processed_by = Column(String, nullable=True)
    fine = Column(Float, default=0.0)
    fine_paid = Column(Boolean, default=False)
    fine_paid_by = Column(String, nullable=True)
    fine_paid_at = Column(DateTime(timezone=True), nullable=True)


class FinePayment(BookRentalModelBase):
    __tablename__ = "fine_payments"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    rental_id = Column(String, ForeignKey("rentals.id"), nullable=False, index=True)
    amount = Column(Float, nullable=False)
    paid_by = Column(String, nullable=False)
    paid_at = Column(DateTime(timezone=True), server_default=func.now())
    notes = Column(Text, nullable=True)
