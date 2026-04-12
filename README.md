# Event Booking API

### Implementation of REST API for event ticket booking system. The project is built with an emphasis on clean architecture, data validation, and business rules processing.

## 🚀 How to Run

1. **Clone the repository:**
   ```bash
   git clone https://gitlab.com/Dimasikk/event-booking-fastapi
   cd event-booking-fastapi
    ```
2. **Run the database and application via Docker:**
    ```bash
    docker-compose up -d --build
    ```
Once launched, go to: http://localhost:8000/docs (Swagger UI).

## 🏗️ Architecture Decisions

### For this project, I chose Layered Architecture to ensure Separation of Concerns:

1. API Layer (app/api/): FastAPI routers. Responsible only for incoming HTTP requests, validation of Pydantic schemes,
   and return of correct HTTP statuses (201, 400, 404, 409).
2. Service Layer (app/services.py): The "brain" of the application. All business logic is concentrated here: checking
   ticket limits (max. 4 per user), calculating the price, and generating booking_ref.
3. Data Access Layer (app/crud.py): Pure CRUD. Solely responsible for executing SQL queries through SQLAlchemy. He
   doesn't know about business rules, he only manipulates data.
4. Schemas Layer (app/schemas.py): Using Pydantic models to rigorously type input and output.

## 🔍 Observations & Observations

* Seed Data Issues: I noticed that the seed.sql file contains events with zero capacity (max_capacity:0) and one event
  with a negative price.
    * Solution: Added validation in Pydantic to check the price (gt=0) and logical check in the service, which prohibits
      reservations if there are no seats.
* Race Condition: In the current implementation, there is a risk of "overbooking" if two users buy the last ticket at
  the same time.
    * Solutions for the future: Using SELECT FOR UPDATE (database locking) or switching to atomic updates at the SQL
      level (UPDATE ... SET capacity = capacity - 1 WHERE capacity > 0).
* Atomicity: booking_ref generation is based on MD5 (user_id + event_id + timestamp), which guarantees uniqueness and
  meets the requirements of the technical specifications.

## 🛠️ Technology stack

* Framework: FastAPI (Asynchronous)
* ORM: SQLAlchemy 2.0 (Async)
* Database: PostgreSQL
* Validation: Pydantic v2
* Containerization: Docker & Docker Compose

## 📈 What can be improved (Future Improvements)

1. Authentication: Add JWT authorization to separate the rights of the regular user and admin.
2. Pagination: Implement pagination for the event list (GET /events) to avoid overloading with large amounts of data.
3. Logging: Add structured logging (e.g. via structlog) to track errors in real-time.
4. Unit Tests: Cover services.py with tests (pytest) to guarantee the correctness of business logic without connecting
   to the database.
