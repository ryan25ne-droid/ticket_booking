# Project goal-
To build a ticket booking system where the users can see a list of events, see which tickets/seats are available for each event, book one/multiple seats, cancel a seat and view their own bookings. Two users should never be able to book the same seat

# Entities of the system-
1) The user- who performs the operations such as booking, cancellation and viewing current status of tickets/events

2) The event- A concert or a show, with a name and a date

3) Seat- A single seat for one event, with a unique id, a seat label (e.g. A12), a location/section and a price. It is either available or booked. 

4) Booking- Links one user to one specific seat and can be cancelled


# Functionalities of the system- 
1) A user can view all scheduled events on the relevant dates

2) A user can view all available seats for an event, along with its location and current price

3) A user can book an available seat at any time before it is booked by another user

4) A user can cancel their booking at any time before the event date

5) A user can view their current bookings of all seats in all events at all times 

6) Two users can never book the same seat

# Main principles-
1) Concurrency (can be implemented using Test and Set or Peterson Solution?)
2) Implementation of ACID properties in DBMS

# Out of scope (for now)
Payments, refunds, frontend, admin dashboard

# Tech Stack
1) Python
2) MySQL
3) Docker
4) FastAPI

# How to run
1. Clone the repo and create a virtual environment:
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt

2. Create the database:
   mysql -u root -p < schema.sql
   mysql -u root -p < seed.sql

3. Set your MySQL password and start the server:
   set DB_PASSWORD=your_password
   uvicorn api:app --reload

4. Open http://127.0.0.1:8000/docs to try the API.

# Running tests
pytest

# Project structure
- models.py: Seat, Event, User, Booking classes
- booking_service.py: booking and cancellation logic
- api.py: FastAPI endpoints
- database.py: MySQL connection
- schema.sql / seed.sql: database tables and sample data

# Ticket Booking API

A REST API backend for browsing events and booking seats, built to guarantee
that two users can never book the same seat, even under concurrent requests.

**Stack:** Python, FastAPI, MySQL (PyMySQL, raw SQL), JWT auth, pytest

## Features
- Register and log in (Argon2-hashed passwords, JWT access tokens)
- Browse events and available seats (public)
- Book and cancel seats, view your own bookings (authenticated)
- Ownership checks: you can only cancel your own bookings

## How double-booking is prevented
Booking runs inside a transaction. The seat row is read with
`SELECT ... FOR UPDATE`, which takes an exclusive row lock until commit.
Concurrent requests for the same seat queue up, see the committed result,
and receive `409 Conflict`. Different seats are different rows, so they
don't block each other. The seat update and booking insert commit atomically.

## Database design
users, events, seats, bookings. [Add a small diagram or table list.]
- A booking links a user to a seat; the seat knows its event.
- Cancelled bookings are kept (`is_cancelled`) for history.
- `UNIQUE (event_id, label)` and foreign keys enforce consistency.

## API overview
| Method | Endpoint | Auth | Description |
|---|---|---|---|
| POST | /register | No | Create account |
| POST | /login | No | Get access token |
| GET | /events | No | List events |
| GET | /events/{id}/seats | No | Available seats |
| POST | /bookings | Yes | Book a seat |
| DELETE | /bookings/{id} | Yes | Cancel your booking |
| GET | /users/me/bookings | Yes | Your bookings |

## Run it locally
1. `git clone ...` and `cd ticket_booking`
2. `python -m venv venv` then `venv\Scripts\activate`
3. `pip install -r requirements.txt`
4. Create the database: run `schema.sql`, then `seed.sql` in MySQL
5. Set environment variables (see `.env.example`): `DB_PASSWORD`, `SECRET_KEY`
6. `uvicorn api:app --reload`, then open http://127.0.0.1:8000/docs

## Tests
`pytest` runs the API tests against a separate test database.
[Add after the concurrency test: "A 20-thread test verifies exactly one
booking succeeds and 19 get 409."]

## Limitations and next steps
- Books one seat per request
- No roles (no admin); events and seats are inserted via SQL
- No payments or refunds
- Access tokens expire after 30 minutes, with no refresh tokens
- Docker setup planned
