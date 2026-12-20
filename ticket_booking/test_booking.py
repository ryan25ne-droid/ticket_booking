from datetime import date
import pytest
from models import Event, User
from booking_service import BookingSystem


def test_book_free_seat():
    system = BookingSystem()
    event = Event("Concert", date(2027, 1, 15), 10, 100)
    alice = User(1, "Alice", "alice@example.com")

    system.book(alice, event, 3)

    assert event._find_seat(3).is_booked is True


def test_double_booking_fails():
    system = BookingSystem()
    event = Event("Concert", date(2027, 1, 15), 10, 100)
    alice = User(1, "Alice", "alice@example.com")
    bob = User(2, "Bob", "bob@example.com")

    system.book(alice, event, 3)

    with pytest.raises(ValueError):
        system.book(bob, event, 3)