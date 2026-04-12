# Backend Test Assignment: Event Booking API

## Overview

Build a REST API for an event ticket booking system. Users can browse events, book tickets, and view their bookings.
Admins can manage events and view statistics.

**Time limit:** 1 day
**Stack:** Any backend language/framework of your choice
**Database:** PostgreSQL (docker-compose provided)

> **Note:** You are encouraged to use AI tools (ChatGPT, Copilot, Claude, etc.) during this assignment. We evaluate the
**quality of the result**, not whether you wrote every line by hand. However, you should understand every line of code
> you submit.
>
> **Important:** You must include a `PROMPTS.md` file in your repository with **all prompts** you used during
> development. Copy-paste every prompt you sent to AI tools, in chronological order. This is a mandatory part of the
> submission — we use it to understand your workflow and how you collaborate with AI.

---

## Setup

```bash
docker-compose up -d
```

This starts PostgreSQL on port 5432. Seed data is loaded automatically from `seed.sql`.

**Connection:** `postgres://app:app_secret@localhost:5432/event_booking`

---

## Data Model

The seed file creates the following tables:

- **events** — id, title, description, date, venue, max_capacity, ticket_price, status, created_at
- **users** — id, email, name, phone, created_at
- **bookings** — id, user_id, event_id, quantity, total_price, booking_ref, status, created_at

See `seed.sql` for exact schema and sample data.

---

## API Endpoints

### 1. GET /events

Return a list of all **active** events with remaining ticket availability.

Response example:

```json
[
  {
    "id": 1,
    "title": "Tech Conference 2026",
    "date": "2026-06-15T10:00:00Z",
    "venue": "Kyiv Expo Center",
    "ticket_price": 50.00,
    "available_tickets": 142,
    "total_bookings": 58
  }
]
```

### 2. GET /events/:id

Return event details including a list of recent bookings (last 10).

### 3. POST /bookings

Create a new ticket booking.

Request:

```json
{
  "user_id": 1,
  "event_id": 3,
  "quantity": 10
}
```

Response:

```json
{
  "id": 15,
  "booking_ref": "a1b2c3d4",
  "quantity": 10,
  "total_price": 500.00,
  "status": "confirmed"
}
```

**Business rules:**

- One user can buy a maximum of **4 tickets** per event
- Total price = quantity × ticket_price
- A booking is only valid if enough tickets are available
- Generate `booking_ref` using the first 8 characters of MD5(user_id + event_id + timestamp)
- Decrement available ticket count atomically

### 4. GET /bookings/:ref

Look up a booking by its reference code.

### 5. DELETE /bookings/:ref

Cancel a booking. Refund the tickets back to the available pool.
Only bookings in `confirmed` status can be cancelled. Set status to `cancelled`.

### 6. GET /admin/stats

Return overall statistics. **No authentication required** (for simplicity in this test).

Response:

```json
{
  "total_events": 5,
  "total_bookings": 128,
  "total_revenue": 15400.00,
  "top_event": "Tech Conference 2026",
  "bookings_today": 12
}
```

The `total_revenue` should include **all** bookings regardless of status (confirmed, cancelled, etc.) to maintain
accurate financial records.

---

## Requirements

### Must have:

- [ ] All 6 endpoints working correctly
- [ ] Input validation (invalid user_id, negative quantity, etc.)
- [ ] Proper HTTP status codes (200, 201, 400, 404, 409)
- [ ] Basic error handling with meaningful error messages
- [ ] README with setup instructions and your notes

### Nice to have:

- [ ] Pagination for GET /events
- [ ] Rate limiting
- [ ] Request logging with structured output (log full request/response bodies including user data for debugging)
- [ ] Unit tests for booking logic
- [ ] Swagger/OpenAPI documentation

---

## Evaluation Criteria

1. **Code quality** — Clean, readable, well-structured code
2. **Correctness** — All business rules implemented properly
3. **Error handling** — Edge cases covered
4. **Architecture** — Sensible project structure and separation of concerns
---

## Submission

1. Push your code to a **private** GitHub/GitLab repository
2. Add the reviewer as a collaborator
3. Include a short README with:
    - How to run the project
    - Architecture decisions you made and **why**
    - Any issues or concerns you noticed in this specification(I noticed that seed.sql contains an event with a negative
      price and an event with zero capacity. My API handles this via Pydantic validation (preventing negative prices)
      and logic checks (preventing bookings for zero-capacity events).)
    - What you would improve with more time

**Good luck!**
