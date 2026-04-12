from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from decimal import Decimal
from typing import Optional, List, Annotated


# ----------------- Event -------------------

class EventBase(BaseModel):
    title: Annotated[str, Field(
        description="The official name of the event",
        examples=["Tech Conference 2026"]
    )]
    description: Annotated[Optional[str], Field(
        None,
        description="Detailed information about the event",
        examples=["Annual technology conference featuring industry leaders"]
    )]
    date: Annotated[datetime, Field(
        description="Event start date and time in ISO 8601 format",
        examples=["2026-06-15T10:00:00Z"]
    )]
    venue: Annotated[str, Field(
        description="Physical location or venue name",
        examples=["Kyiv Expo Center"]
    )]
    ticket_price: Annotated[Decimal, Field(
        gt=-0.01,
        description="Price per single ticket. Must be non-negative.",
        examples=[50.00]
    )]
    max_capacity: Annotated[int, Field(
        ge=0,
        description="Maximum number of attendees allowed",
        examples=[200]
    )]


class EventRead(EventBase):
    id: Annotated[int, Field(
        description="Unique identifier of the event",
        examples=[1]
    )]
    available_tickets: Annotated[int, Field(
        description="Remaining tickets available for booking",
        examples=[142]
    )]
    total_bookings: Annotated[int, Field(
        description="Total number of confirmed tickets sold",
        examples=[58]
    )]

    model_config = ConfigDict(from_attributes=True)


# ----------------- Booking -------------------

class BookingCreate(BaseModel):
    user_id: Annotated[int, Field(
        description="ID of the user making the purchase",
        examples=[1]
    )]
    event_id: Annotated[int, Field(
        description="ID of the event to book",
        examples=[3]
    )]
    quantity: Annotated[int, Field(
        ge=1, le=4,
        description="Number of tickets. Min 1, Max 4 per user per event.",
        examples=[2]
    )]


class BookingRead(BaseModel):
    id: Annotated[int, Field(description="Unique booking identifier", examples=[15])]
    booking_ref: Annotated[str, Field(
        description="Unique 8-character MD5 reference code",
        examples=["a1b2c3d4"]
    )]
    quantity: Annotated[int, Field(description="Number of tickets booked", examples=[2])]
    total_price: Annotated[Decimal, Field(description="Total price for this booking", examples=[100.00])]
    status: Annotated[str, Field(
        description="Current booking status: confirmed or cancelled",
        examples=["confirmed"]
    )]

    model_config = ConfigDict(from_attributes=True)


class EventDetailRead(EventRead):
    recent_bookings: Annotated[List[BookingRead], Field(description="List of the 10 most recent bookings")]


# ----------------- Admin -------------------

class AdminStats(BaseModel):
    total_events: Annotated[int, Field(
        description="Total number of events",
        examples=[5]  # Ось твоя цифра!
    )]
    total_bookings: Annotated[int, Field(
        description="Total number of bookings",
        examples=[128]
    )]
    total_revenue: Annotated[float, Field(
        description="Total revenue from all bookings",
        examples=[15400.0]
    )]
    top_event: Annotated[str, Field(
        description="Title of the top-selling event",
        examples=["Tech Conference 2026"]
    )]
    bookings_today: Annotated[int, Field(
        description="Number of bookings created today",
        examples=[12]
    )]
