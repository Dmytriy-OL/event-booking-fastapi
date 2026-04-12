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


@router.post("/", response_model=BookingRead, status_code=status.HTTP_201_CREATED)
async def create_booking(payload: BookingCreate, db: AsyncSession = Depends(get_db)):
    event_result = await db.execute(select(Event).where(Event.id == payload.event_id))
    event = event_result.scalar_one_or_none()

    if not event:
        raise HTTPException(status_code=404, detail="Event not found")

    # 2. Перевірка ліміту: максимум 4 квитки на одного користувача для одного івенту
    existing_bookings_query = select(func.sum(Booking.quantity)).where(
        Booking.user_id == payload.user_id,
        Booking.event_id == payload.event_id,
        Booking.status == 'confirmed'
    )
    existing_result = await db.execute(existing_bookings_query)
    current_count = existing_result.scalar() or 0

    if current_count + payload.quantity > 4:
        raise HTTPException(
            status_code=400,
            detail=f"User already has {current_count} tickets. Limit is 4 per event."
        )

    # 3. Перевірка наявності квитків (місткість залу)
    total_booked_query = select(func.sum(Booking.quantity)).where(
        Booking.event_id == payload.event_id,
        Booking.status == 'confirmed'
    )
    total_booked_result = await db.execute(total_booked_query)
    total_booked = total_booked_result.scalar() or 0

    if total_booked + payload.quantity > event.max_capacity:
        raise HTTPException(
            status_code=409,
            detail="Not enough tickets available for this event"
        )

    # 4. Генерація booking_ref: MD5(user_id + event_id + timestamp)
    timestamp = str(datetime.utcnow().timestamp())
    raw_ref = f"{payload.user_id}{payload.event_id}{timestamp}"
    booking_ref = hashlib.md5(raw_ref.encode()).hexdigest()[:8]

    # 5. Створення та збереження запису
    new_booking = Booking(
        user_id=payload.user_id,
        event_id=payload.event_id,
        quantity=payload.quantity,
        total_price=event.ticket_price * payload.quantity,
        booking_ref=booking_ref,
        status="confirmed"
    )

    db.add(new_booking)
    await db.commit()
    await db.refresh(new_booking)

    return new_booking
