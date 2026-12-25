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

