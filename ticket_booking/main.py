''' ticket_booking/
├── models.py            # Seat, Event, User, Booking
├── booking_service.py   # booking/cancelling logic, "my bookings"
├── main.py              # demo script that tries everything
└── README.md '''

'''Virtual environment- A private folder of Python packages for one project. Without it, every pip install goes into your global Python, and different projects can end up needing conflicting versions of the same library. With it, ticket_booking gets its own set of packages (pytest, MYSQL, FastAPI) and nothing leaks between projects '''


from datetime import date
from models import Event, User
from booking_service import BookingSystem

system= BookingSystem()
event= Event("Concert", date(2027, 1, 15), 10, 100)
alice= User(1, "Alice", "alice@example.com")
bob= User(2, "Bob", "bob@example.com")

b1= system.book(alice, event, 3)
print("Alice booked:", b1.seat.label)

try:
    system.book(bob, event, 3)          # should fail: already booked
except ValueError as e:
    print("Bob failed:", e)

system.book(bob, event, 4)
print("Alice's bookings:", [b.seat.label for b in system.get_user_bookings(alice)])
print("Bob's bookings:", [b.seat.label for b in system.get_user_bookings(bob)])

try:
    system.cancel(bob, b1.id)           # should fail: not Bob's booking
except ValueError as e:
    print("Cancel failed:", e)

system.cancel(alice, b1.id)
print("Available:", [s.label for s in event.get_available_seats()])

# To run FastAPI, uvicorn api:app --reload. To stop the server press CTRL+ C.

# To open venv, use venv\Scripts\activate in terminal. to close type deactivate
''' An endpoint is just a normal Python function with one line above it:
@app.get("/")   # this line says: "when someone visits /, run this"
def home():
    return {"message": "Ticket booking API is running"}'''