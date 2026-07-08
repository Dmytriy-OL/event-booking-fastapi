from datetime import date
from sqlalchemy import case
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.models import Event, Booking


# ----------------- Event -------------------
def get_base_event_query():
    """Creates a basic query with all ticket counts"""
    confirmed_tickets = func.coalesce(
        func.sum(case((Booking.status == 'confirmed', Booking.quantity), else_=0)), 0
    )

    available_tickets = func.greatest(0, Event.max_capacity - confirmed_tickets)

    return select(
        Event.id, Event.title, Event.description, Event.date,
        Event.venue, Event.ticket_price, Event.max_capacity,
        # (Event.max_capacity - confirmed_tickets).label("available_tickets"),
        confirmed_tickets.label("total_bookings"),
        available_tickets.label("available_tickets")
    ).outerjoin(Booking, Event.id == Booking.event_id).group_by(Event.id)


async def fetch_active_events(db: AsyncSession, skip: int = 0, limit: int = 100):
    """Gets a list of all ACTIVE events"""
    query = get_base_event_query().where(Event.status == 'active').offset(skip).limit(limit)

    result = await db.execute(query)
    return result.mappings().all()


async def fetch_event_stats_by_id(db: AsyncSession, event_id: int):
    """Receives the details of ONE event per ID"""
    query = get_base_event_query().where(Event.id == event_id)

    result = await db.execute(query)
    return result.mappings().first()


async def fetch_recent_bookings(db: AsyncSession, event_id: int, limit: int = 10):
    """Receives the latest N bookings for a specific event"""
    query = (
        select(Booking)
        .where(Booking.event_id == event_id)
        .order_by(Booking.created_at.desc())
        .limit(limit)
    )
    result = await db.execute(query)
    return result.scalars().all()


# ----------------- Admin -------------------
async def fetch_total_events_count(db: AsyncSession):
    """Returns the total number of events in the database."""
    return await db.scalar(select(func.count(Event.id))) or 0


async def fetch_total_bookings_count(db: AsyncSession):
    """Returns the total number of bookings across all events."""
    return await db.scalar(select(func.count(Booking.id))) or 0


async def fetch_total_revenue(db: AsyncSession):
    """Calculates the sum of all booking prices."""
    return await db.scalar(select(func.sum(Booking.total_price))) or 0


async def fetch_top_selling_event_title(db: AsyncSession):
    """Identifies the event with the highest number of tickets sold."""
    query = (
        select(Event.title)
        .join(Booking)
        .where(Booking.status == 'confirmed')
        .group_by(Event.id, Event.title)
        .order_by(func.sum(Booking.quantity).desc())
        .limit(1)
    )
    return await db.scalar(query)


async def fetch_bookings_count_by_date(db: AsyncSession, target_date: date):
    """Counts how many bookings were created on a specific calendar date."""
    query = (
        select(func.count(Booking.id))
        .where(func.date(Booking.created_at) == target_date)
    )
    return await db.scalar(query) or 0


# ----------------- Booking -------------------
async def get_event_by_id(db: AsyncSession, event_id: int):
    """Gets the event"""
    return await db.get(Event, event_id)


async def get_user_tickets_count(db: AsyncSession, user_id: int, event_id: int):
    """Counts the number for the user"""
    query = select(func.sum(Booking.quantity)).where(
        Booking.user_id == user_id,
        Booking.event_id == event_id,
        Booking.status == 'confirmed'
    )
    return await db.scalar(query) or 0


async def get_event_total_booked(db: AsyncSession, event_id: int):
    """Calculates the total occupancy"""
    query = select(func.sum(Booking.quantity)).where(
        Booking.event_id == event_id,
        Booking.status == 'confirmed'
    )
    return await db.scalar(query) or 0


async def save_new_booking(db: AsyncSession, booking: Booking):
    """Saves the finished object"""
    db.add(booking)
    await db.commit()
    await db.refresh(booking)
    return booking
