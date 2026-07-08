from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.models import Booking
from app.schemas import BookingCreate, BookingRead
from app.services import create_booking_service

router = APIRouter()


@router.post("/", response_model=BookingRead, status_code=status.HTTP_201_CREATED)
async def create_booking(payload: BookingCreate, db: AsyncSession = Depends(get_db)):
    """
        Register a new booking for a specific event.
         Checks for event existence, user ticket limits (max 4), and venue capacity.
    """
    booking, error_message = await create_booking_service(db, payload)

    if error_message:
        if error_message == "Event not found":
            raise HTTPException(status_code=404, detail=error_message)

        if "limit exceeded" in error_message:
            raise HTTPException(status_code=400, detail=error_message)

        if error_message == "Not enough tickets":
            raise HTTPException(status_code=409, detail=error_message)

    return booking


@router.get("/{booking_ref}", response_model=BookingRead)
async def get_booking(booking_ref: str, db: AsyncSession = Depends(get_db)):
    """
        Retrieve booking details using its unique 8-character reference code.
    """
    query = select(Booking).where(Booking.booking_ref == booking_ref)
    result = await db.execute(query)
    booking = result.scalar_one_or_none()

    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    return booking


@router.delete("/{booking_ref}")
async def cancel_booking(booking_ref: str, db: AsyncSession = Depends(get_db)):
    """
        Cancel an existing confirmed booking.
        Changes status to 'cancelled'. Only 'confirmed' bookings can be processed.
    """
    query = select(Booking).where(Booking.booking_ref == booking_ref)
    result = await db.execute(query)
    booking = result.scalar_one_or_none()

    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")

    if booking.status != "confirmed":
        raise HTTPException(status_code=400, detail="Only confirmed bookings can be cancelled")

    booking.status = "cancelled"
    await db.commit()
    return {"message": "Booking cancelled successfully"}

