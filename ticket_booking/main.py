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

