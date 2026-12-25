from datetime import date
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from models import Event
from models import Event, User
from booking_service import BookingSystem

app= FastAPI()

events={
    1: Event("Concert", date(2027, 1, 15), 10, 100),
    2: Event("Comedy Night", date(2027, 2, 1), 20, 50),
}
users= {
    1: User(1, "Asha", "asha@example.com"),
    2: User(2, "Ravi", "ravi@example.com"),
}

booking_system = BookingSystem()   # created once so it remembers all bookings. BookingSystem in the class and booking_system is an instance

class BookingRequest(BaseModel):
    user_id: int
    event_id: int
    seat_id: int
# If someone sends text instead of a number, or leaves a field out, FastAPI rejects the request automatically with a 422 error

@app.get("/")
@app.get("/")
def home():
    return {"message": "Ticket booking API is running"}


@app.get("/users")    
def list_users():
    return [
        {"id": u.id, "name": u.name, "email": u.email}
        for u in users.values()  # unpacking key, value pairs
    ]

@app.get("/events")    
def list_events():
    return [
        {"id": event_id, "name": e.name, "date": e.event_date}
        for event_id, e in events.items()
    ]

@app.get("/events/{event_id}/seats")   # event_id is a path parameter]
def get_seats(event_id: int):
    if event_id not in events:
        raise HTTPException(status_code=404, detail="Event not found")
    event= events[event_id]

    available= event.get_available_seats()
    return [
        {"id": seat.id, "label": seat.label, "price": seat.price}
        for seat in available
    ]

@app.get("/users/{user_id}/bookings")
def my_bookings(user_id: int):
    if user_id not in users:
        raise HTTPException(status_code= 404, detail= "User not found")

    bookings = booking_system.get_user_bookings(users[user_id])
    return [
        {
            "booking_id": b.id,
            "event": b.event.name,
            "date": b.event.event_date,
            "seat": b.seat.label,
        }
        for b in bookings
    ]

@app.post("/bookings", status_code= 201)
def create_booking(request: BookingRequest):   # request: BookingRequest tells FastAPI to read the JSON body and build that object.
    if request.user_id not in users:
        raise HTTPException(status_code= 404, detail= "User not found")
    if request.event_id not in events:
        raise HTTPException(status_code=404, detail="Event not found")
    
    user= users[request.user_id]
    event = events[request.event_id]

# try/except catches ValueError and turns it into an HTTP error
    try:
        booking = booking_system.book(user, event, request.user_id)
    except ValueError as e:
        raise HTTPException(status_code= 409, detail= str(e))
    
    return [{
        "booking_id": booking.id, "event": event.name, "seat": booking.seat.label, "price": booking.seat.price,
    }]

@app.delete("/bookings/{booking_id}")
def cancel_booking(booking_id: int, user_id: int):
    if user_id not in users:
        raise HTTPException(status_code= 404, detail= "User not found")
    # if booking_id not in booking_system(user_id).bookings:
    #     raise HTTPException(status_code= 404, detail= "Booking not found")
# Not needed cause cancel already checks validity of booking
    user= users[user_id]

    try:
        booking_system.cancel(user, booking_id)
    except ValueError as e:
        raise HTTPException(status_code= 409, detail= str(e))

    return {"message": "Booking cancelled"}

    # 1. 404 if user_id not in users
    # 2. try: booking_system.cancel(user, booking_id)
    # 3. except ValueError as e: raise HTTPException(...)
    # 4. return {"message": "Booking cancelled"}