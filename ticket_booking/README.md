# Ticket Booking System

This project consists of a REST API backend for browsing events and booking seats, built to guarantee that two users can never book the same seat, even under concurrent requests.

# Stack: 
Python, FastAPI, MySQL (PyMySQL, raw SQL), JWT authentication, pytest

# Features

1) Register and log in (Argon2-hashed passwords, JWT access tokens)
2) Browse events and available seats (public)
3) Book and cancel seats, and view your own bookings (authenticated)
4) Ownership checks: you can only cancel your own bookings
5) Role-based access: admins can create events, and their seats are generated automatically in one transaction
6) Concurrency-safe booking and cancellation using database transactions and row locks

# How double-booking is prevented? (To address concurrent bookings)

1) Booking runs inside a transaction. The seat row is read with SELECT... FOR UPDATE, which takes an exclusive row lock that is held until commit or rollback. Concurrent requests for the same seat queue up, see the committed result, and receive 409 Conflict. Different seats are different rows, so they don't block each other.

2) The seat update and the booking insert commit atomically: either both happen or neither does.

3) Cancellation locks the booking row first, then the seat row, so that 2 simultaneous cancellations of the same booking cannot free the seat twice. Locks are always taken in the same order to avoid deadlocks.

4) A Python-level lock would not work here, because the server may run several worker processes. The lock has to live in the database, which is the one place all processes share.


# ACID in this project

1) Atomicity	Seat update and booking insert (and event and seat creation) commit together or roll back together
2) Consistency	Foreign keys, UNIQUE (event_id, label), unique emails and NOT NULL columns keep data valid
3) Isolation	SELECT ... FOR UPDATE row locks stop concurrent bookings from interfering
4) Durability	Committed data is persisted by MySQL's InnoDB engine


# Security

1) Passwords are stored as Argon2 hashes (pwdlib), never in plain text
2) JWT access tokens (signed, expire after 30 minutes)
3) The user's identity comes from the token, never from the request body
4) All SQL uses parameterized queries to prevent SQL injection
5) Secrets (DB_PASSWORD, SECRET_KEY) are read from environment variables
6) Admin role is checked against the database on every admin request, so revoking admin rights takes effect immediately; admins cannot be created through /register


# Database design

1) Tables- users, events, seats, bookings.

2) A booking links a user to a seat; the seat knows its event
3) Cancelled bookings are kept (is_cancelled) to preserve history
4) UNIQUE (event_id, label) and foreign keys enforce consistency
5) users.role is 'user' or 'admin'


# API overview
Method	Endpoint	Auth	Description
POST	/register	No	Create an account
POST	/login	No	Get an access token
GET	/events	No	List events
GET	/events/{id}/seats	No	List available seats for an event
POST	/bookings	Yes	Book a seat
DELETE	/bookings/{id}	Yes	Cancel your booking
GET	/users/me/bookings	Yes	List your bookings
POST	/events	Admin	Create an event and its seats

# Status codes used-

201 created, 400 invalid request, 401 missing or invalid token, 403 not allowed (not your booking, or not an admin), 404 not found, 409 conflict (seat already booked, booking already cancelled), 422 invalid input.

# Run it locally

1) Clone the repo and create a virtual environment:
git clone <your-repo-url>
cd ticket_booking
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt

2) Create the database:
mysql -u root -p < schema.sql
mysql -u root -p < seed.sql

3) Set environment variables (Windows):
set DB_PASSWORD=your_mysql_password
set SECRET_KEY=your_long_random_string

4) Generate a key with: python -c "import secrets; print(secrets.token_hex(32))"

5) Start the server:
uvicorn api:app --reload

6) Open http://127.0.0.1:8000/docs to try the API. Use the Authorize button after registering and logging in.

7) To create an admin, register normally, then promote the user in MySQL- 
sql
UPDATE users SET role = 'admin' WHERE email = 'you@example.com';

8) Tests
pytest
Unit tests for the booking logic
API tests using FastAPI's TestClient, run against a separate test database (configured in conftest.py)
Concurrency tests (tests/test_concurrency.py): 20 users race for the same seat, and exactly 1 booking succeeds while 19 receive 409. A second test fires 20 simultaneous cancellations of one booking, and exactly 1 succeeds.


# Project structure

1) api.py: creates the FastAPI app and includes routers
2) authentication.py: registration, login, JWT creation, get_current_user, require_admin
3) database.py: MySQL connection
4) models.py, booking_service.py: original in-memory implementation of the booking logic
5) schema.sql, seed.sql: database tables and sample data
6) tests/: unit, API and concurrency tests


# Limitations and next steps

1) One seat per booking request (booking several seats atomically would mean locking them in a consistent order)
2) No payments or refunds
3) Access tokens expire after 30 minutes, with no refresh tokens
4) Admins can create events but not edit or delete them
5) No frontend; the API is explored through the auto-generated /docs page
6) Docker setup planned
