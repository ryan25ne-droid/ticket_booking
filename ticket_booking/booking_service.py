from models import Booking

class BookingSystem:
    def __init__(self):
        self.bookings= []
        self._next_id= 1

    def book(self, user, event, seat_id):
        event.book_seat(seat_id)              # raises ValueError if invalid or taken
        seat = event._find_seat(seat_id)
        booking = Booking(self._next_id, user, event, seat)
        self._next_id += 1
        self.bookings.append(booking)
        return booking

    def cancel(self, user, booking_id):
        booking = self._find_booking(booking_id)
        if booking.user.id != user.id:
            raise ValueError("You can only cancel your own bookings")
        if booking.is_cancelled:
            raise ValueError("Booking is already cancelled")
        booking.event.cancel_seat(booking.seat.id)   # frees the seat, checks event date
        booking.is_cancelled = True

    def get_user_bookings(self, user):
        return [b for b in self.bookings
                if b.user.id == user.id and not b.is_cancelled]

    def _find_booking(self, booking_id):
        for booking in self.bookings:
            if booking.id == booking_id:
                return booking
        raise ValueError(f"Booking {booking_id} does not exist")