from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from app.database import get_db
from app.schemas import EventRead, EventDetailRead
from app import services

router = APIRouter()


@router.get("/", response_model=List[EventRead])
async def read_events(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    """
        Get a list of all active events.
        Shows basic info: title, date, venue, and ticket availability
     """
    return await services.get_events_list(db, skip=skip, limit=limit)


@router.get("/{event_id}", response_model=EventDetailRead)
async def read_event(event_id: int, db: AsyncSession = Depends(get_db)):
    """
        Get full details for a specific event.
        Includes extended statistics and the 10 most recent bookings.
    """
    event_data = await services.get_event_details(db, event_id)

    if not event_data:
        raise HTTPException(status_code=404, detail="Event not found")

    return event_data
