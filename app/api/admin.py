from app import services
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.schemas import AdminStats

router = APIRouter()


@router.get("/stats", response_model=AdminStats)
async def get_stats(db: AsyncSession = Depends(get_db)):
    """Get global dashboard statistics. Includes total events, bookings, revenue, and daily activity"""
    return await services.get_admin_dashboard_stats(db)
