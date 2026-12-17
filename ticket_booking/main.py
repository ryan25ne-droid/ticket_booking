from datetime import date

class Event:
    def __init__(self, name, date, total_seats):
        self.name= name
        self.date= date
        self.total_seats= total_seats
        self.booked_seats= []


event = Event("Concert", date(2026, 12, 25), 10)
print(event.name, event.date, event.total_seats)