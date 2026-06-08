from fastapi import APIRouter, Depends, HTTPException, status

from rental_service.models import Rental
from rental_service.schemas import (
    FinePaymentResponse,
    PayFineRequest,
    RentalCheckResponse,
    RentalListResponse,
    RentalResponse,
    RentRequest,
)
from rental_service.service import (
    async_session_factory,
    calculate_and_update_fines,
    check_rental_eligibility,
    get_active_overdue_count,
    get_active_rental_count,
    get_all_rentals,
    get_book_title,
    get_fines,
    get_overdue_rentals,
    get_unpaid_fines_total,
    get_user_name,
    get_user_rentals,
    pay_fine,
    rent_book,
    return_book,
)
from shared.auth import get_current_user, require_role
from shared.config import settings
from shared.database import BookRentalModelBase, create_engine

router = APIRouter(prefix="/rentals", tags=["rentals"])


async def init_db():
    from auth_service.models import User
    from rental_service.models import FinePayment, Rental

    for db_path, tables in [
        (settings.rentals_db_path, [Rental.__table__, FinePayment.__table__]),
        (settings.auth_db_path, [User.__table__]),
    ]:
        engine = create_engine(str(db_path))
        async with engine.begin() as conn:
            await conn.exec_driver_sql("PRAGMA journal_mode=WAL")
            await conn.exec_driver_sql("PRAGMA foreign_keys=ON")
            await conn.run_sync(lambda sync_conn: BookRentalModelBase.metadata.create_all(
                sync_conn, tables=tables, checkfirst=True
            ))
            # add new columns if missing (safe for existing DBs)
            for col in ("fine_paid", "fine_paid_by", "fine_paid_at"):
                try:
                    await conn.exec_driver_sql(f"ALTER TABLE rentals ADD COLUMN {col}")
                except Exception:
                    pass
        await engine.dispose()


@router.post("", response_model=RentalResponse, status_code=status.HTTP_201_CREATED)
async def rent_endpoint(body: RentRequest, user=Depends(get_current_user)):
    if user["role"] == "user" and not user.get("is_verified"):
        raise HTTPException(status_code=400, detail="Email not verified")
    await calculate_and_update_fines(user["id"])
    rental = await rent_book(user["id"], body.book_id, body.days)
    return RentalResponse(
        id=rental.id,
        user_id=rental.user_id,
        user_name=await get_user_name(rental.user_id),
        book_id=rental.book_id,
        book_title=await get_book_title(rental.book_id),
        status=rental.status,
        rented_at=rental.rented_at,
        due_at=rental.due_at,
        fine=rental.fine,
        fine_paid=rental.fine_paid,
    )


@router.put("/{rental_id}/return", response_model=RentalResponse)
async def return_endpoint(rental_id: str, user=Depends(require_role("staff"))):
    rental = await return_book(rental_id, user["id"])
    if not rental:
        raise HTTPException(status_code=404, detail="Rental not found or already returned")
    return RentalResponse(
        id=rental.id,
        user_id=rental.user_id,
        user_name=await get_user_name(rental.user_id),
        book_id=rental.book_id,
        book_title=await get_book_title(rental.book_id),
        status=rental.status,
        rented_at=rental.rented_at,
        due_at=rental.due_at,
        returned_at=rental.returned_at,
        fine=rental.fine,
        fine_paid=rental.fine_paid,
    )


@router.get("/my", response_model=RentalListResponse)
async def my_rentals_endpoint(user=Depends(get_current_user)):
    rentals = await get_user_rentals(user["id"])
    items = []
    for r in rentals:
        items.append(RentalResponse(
            id=r.id,
            user_id=r.user_id,
            user_name=await get_user_name(r.user_id),
            book_id=r.book_id,
            book_title=await get_book_title(r.book_id),
            status=r.status,
            rented_at=r.rented_at,
            due_at=r.due_at,
            returned_at=r.returned_at,
            fine=r.fine,
            fine_paid=r.fine_paid,
        ))
    return RentalListResponse(items=items)


@router.get("", response_model=RentalListResponse)
async def all_rentals_endpoint(
    status: str | None = None,
    user_id: str | None = None,
    overdue: bool | None = None,
    current_user=Depends(require_role("staff")),
):
    if overdue:
        rentals = await get_overdue_rentals()
    else:
        rentals = await get_all_rentals(status, user_id)
    items = []
    for r in rentals:
        items.append(RentalResponse(
            id=r.id,
            user_id=r.user_id,
            user_name=await get_user_name(r.user_id),
            book_id=r.book_id,
            book_title=await get_book_title(r.book_id),
            status=r.status,
            rented_at=r.rented_at,
            due_at=r.due_at,
            returned_at=r.returned_at,
            fine=r.fine,
            fine_paid=r.fine_paid,
        ))
    return RentalListResponse(items=items)


@router.get("/check", response_model=RentalCheckResponse)
async def rental_check_endpoint(user=Depends(get_current_user)):
    await calculate_and_update_fines(user["id"])
    overdue = await get_active_overdue_count(user["id"])
    active = await get_active_rental_count(user["id"])
    unpaid = await get_unpaid_fines_total(user["id"])
    can_rent, reason = await check_rental_eligibility(user["id"])
    return RentalCheckResponse(
        can_rent=can_rent,
        active_count=active,
        has_overdue=overdue > 0,
        unpaid_fines=unpaid,
        reason=reason,
    )


@router.get("/fines", response_model=list[FinePaymentResponse])
async def fines_endpoint(
    paid: bool | None = None,
    user=Depends(get_current_user),
):
    if user["role"] == "user":
        rentals = await get_fines(paid=paid, user_id=user["id"])
    else:
        rentals = await get_fines(paid=paid)
    results = []
    for r in rentals:
        book_title = await get_book_title(r.book_id)
        user_name = await get_user_name(r.user_id)
        paid_by_name = await get_user_name(r.fine_paid_by) if r.fine_paid_by else ""
        results.append(FinePaymentResponse(
            id=r.id,
            rental_id=r.id,
            amount=r.fine,
            paid_by=paid_by_name,
            paid_at=r.fine_paid_at or r.returned_at or r.due_at,
            notes=f"{'Paid' if r.fine_paid else 'Unpaid'} fine for {book_title or r.book_id} - {user_name or r.user_id}",
            fine_paid=r.fine_paid,
        ))
    return results


@router.post("/{rental_id}/pay", response_model=FinePaymentResponse)
async def pay_fine_endpoint(
    rental_id: str,
    body: PayFineRequest,
    user=Depends(get_current_user),
):
    if user["role"] == "user":
        async with async_session_factory() as session:
            rental = await session.get(Rental, rental_id)
            if not rental or rental.user_id != user["id"]:
                raise HTTPException(status_code=404, detail="Rental not found")
            if rental.fine_paid:
                raise HTTPException(status_code=400, detail="Fine already paid")
            if rental.fine <= 0:
                raise HTTPException(status_code=400, detail="No fine to pay")
    payment = await pay_fine(rental_id, user["id"], body.notes)
    return FinePaymentResponse(
        id=payment.id,
        rental_id=payment.rental_id,
        amount=payment.amount,
        paid_by=payment.paid_by,
        paid_at=payment.paid_at,
        notes=payment.notes,
    )
