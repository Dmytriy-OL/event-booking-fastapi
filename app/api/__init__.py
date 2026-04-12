from fastapi import APIRouter
from app.api.events import router as events_router
from app.api.bookings import router as bookings_router
from app.api.admin import router as admin_router

api_router = APIRouter()

api_router.include_router(events_router, prefix="/events", tags=["Events"])
api_router.include_router(bookings_router, prefix="/bookings", tags=["Bookings"])
api_router.include_router(admin_router, prefix="/admin", tags=["Admin"])