from fastapi import APIRouter, Depends, HTTPException, status

from rental_service.schemas import RentalListResponse, RentalResponse, RentRequest
from rental_service.service import (
    get_all_rentals,
    get_book_title,
    get_overdue_rentals,
    get_user_rentals,
    rent_book,
    return_book,
)
from shared.auth import get_current_user, require_role

router = APIRouter(prefix="/rentals", tags=["rentals"])


@router.post("", response_model=RentalResponse, status_code=status.HTTP_201_CREATED)
async def rent_endpoint(body: RentRequest, user=Depends(get_current_user)):
    if user["role"] == "user" and not user.get("is_verified"):
        raise HTTPException(status_code=400, detail="Email not verified")
    rental = await rent_book(user["id"], body.book_id, body.days)
    return RentalResponse(
        id=rental.id,
        book_id=rental.book_id,
        book_title=await get_book_title(rental.book_id),
        status=rental.status,
        rented_at=rental.rented_at,
        due_at=rental.due_at,
    )


@router.put("/{rental_id}/return", response_model=RentalResponse)
async def return_endpoint(rental_id: str, user=Depends(require_role("staff"))):
    rental = await return_book(rental_id, user["id"])
    if not rental:
        raise HTTPException(status_code=404, detail="Rental not found or already returned")
    return RentalResponse(
        id=rental.id,
        book_id=rental.book_id,
        book_title=await get_book_title(rental.book_id),
        status=rental.status,
        rented_at=rental.rented_at,
        due_at=rental.due_at,
        returned_at=rental.returned_at,
    )


@router.get("/my", response_model=RentalListResponse)
async def my_rentals_endpoint(user=Depends(get_current_user)):
    rentals = await get_user_rentals(user["id"])
    items = []
    for r in rentals:
        items.append(RentalResponse(
            id=r.id,
            book_id=r.book_id,
            book_title=await get_book_title(r.book_id),
            status=r.status,
            rented_at=r.rented_at,
            due_at=r.due_at,
            returned_at=r.returned_at,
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
            book_id=r.book_id,
            book_title=await get_book_title(r.book_id),
            status=r.status,
            rented_at=r.rented_at,
            due_at=r.due_at,
            returned_at=r.returned_at,
        ))
    return RentalListResponse(items=items)
