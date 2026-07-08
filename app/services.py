import hashlib
from datetime import datetime, date
from app import crud
from app.models import Booking
from app.schemas import BookingCreate
from sqlalchemy.ext.asyncio import AsyncSession


# ----------------- Booking -------------------

async def create_booking_service(db: AsyncSession, payload: BookingCreate):
    """Booking Creation Orchestrator: Checks Business Logic via CRUD and initiates a save"""
    event = await crud.get_event_by_id(db, payload.event_id)
    if not event:
        return None, "Event not found"

    user_tickets = await crud.get_user_tickets_count(db, payload.user_id, payload.event_id)
    if user_tickets + payload.quantity > 4:
        return None, f"User limit exceeded. Current: {user_tickets}"

    total_booked = await crud.get_event_total_booked(db, payload.event_id)
    if total_booked + payload.quantity > event.max_capacity:
        return None, "Not enough tickets"

    timestamp = str(datetime.utcnow().timestamp())
    raw_ref = f"{payload.user_id}{payload.event_id}{timestamp}"
    booking_ref = hashlib.md5(raw_ref.encode()).hexdigest()[:8]

    new_booking = Booking(
        user_id=payload.user_id,
        event_id=payload.event_id,
        quantity=payload.quantity,
        total_price=event.ticket_price * payload.quantity,
        booking_ref=booking_ref,
        status="confirmed"
    )

    return await crud.save_new_booking(db, new_booking), None


# ----------------- Events -------------------

async def get_events_list(db: AsyncSession, skip: int = 0, limit: int = 100):
    """Service to get all active events for the main page"""
    return await crud.fetch_active_events(db, skip=skip, limit=limit)


async def get_event_details(db: AsyncSession, event_id: int):
    """Service to get a single event with its 10 most recent bookings"""
    event_stats = await crud.fetch_event_stats_by_id(db, event_id)
    if not event_stats:
        return None

    recent_bookings = await crud.fetch_recent_bookings(db, event_id, limit=10)

    event_dict = dict(event_stats)
    event_dict["recent_bookings"] = recent_bookings

    return event_dict


# ----------------- Admin -------------------

async def get_admin_dashboard_stats(db: AsyncSession):
    """
    Orchestrator service that collects all stats for the admin dashboard.
    """
    total_events = await crud.fetch_total_events_count(db)
    total_bookings = await crud.fetch_total_bookings_count(db)
    total_revenue = await crud.fetch_total_revenue(db)
    top_event = await crud.fetch_top_selling_event_title(db)
    bookings_today = await crud.fetch_bookings_count_by_date(db, date.today())

    return {
        "total_events": total_events,
        "total_bookings": total_bookings,
        "total_revenue": float(total_revenue) if total_revenue else 0.0,
        "top_event": str(top_event) if top_event else "N/A",
        "bookings_today": bookings_today
    }
