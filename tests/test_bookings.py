import pytest
from httpx import AsyncClient, ASGITransport
from main import app

@pytest.mark.asyncio
async def test_get_events():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.get("/events/")
    assert response.status_code == 200

@pytest.mark.asyncio
async def test_create_booking_limit_exceeded():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        # Assuming event_id=1 and user_id=1
        response = await ac.post("/bookings/", json={"user_id": 1, "event_id": 1, "quantity": 5})
    assert response.status_code == 422 # Because of Pydantic limit in schemas.py (max 4)
