from datetime import date
from datetime import datetime

class Seat:
    def __init__(self, id, label, price):
        self.id= id
        self.label= label
        self.price= price
        self.is_booked= False   # initially no seat is booked


class Event:
    def __init__(self, name, event_date, total_seats, price):
        self.name= name
        self.event_date= event_date
        self.seats= []

        for i in range(1, total_seats+ 1):
            self.seats.append(Seat(i, f"A{i}", price))

    def _find_seat(self, seat_id):
        for seat in self.seats:
            if seat.id== seat_id:
                return seat
            
        raise ValueError(f"Seat {seat_id} does not exist")

    def _validate_seat(self, seat_id):
        if self.event_date< date.today():
            raise ValueError("This event has already taken place")
                
        return self._find_seat(seat_id)

    def get_available_seats(self):
        return [seat for seat in self.seats if not seat.is_booked]

    def book_seat(self, seat_id):
        seat= self._validate_seat(seat_id)
        
        if seat.is_booked:
            raise ValueError(f"Seat {seat_id} is already booked")
        
        seat.is_booked= True
        return "Seat booked successfully"

    def cancel_seat(self, seat_id):
        seat= self._validate_seat(seat_id)

        if not seat.is_booked:
            raise ValueError(f"Seat {seat_id} hasn't been booked yet")

        seat.is_booked= False
        return "Seat cancelled successfully"


class User:
    def __init__(self, id, name, email):
        self.id= id
        self.name= name
        self.email= email


class Booking:
    def __init__(self, id, user, event, seat):
        self.id= id  #id of booking is separate from user
        self.user= user
        self.event= event
        self.seat= seat
        self.booked_at= datetime.now()
        self.is_cancelled= False