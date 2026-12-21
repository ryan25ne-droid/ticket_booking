from datetime import date
from fastapi import FastAPI, HTTPException
from models import Event

app = FastAPI()

events = {
    1: Event("Concert", date(2027, 1, 15), 10, 100),
    2: Event("Comedy Night", date(2027, 2, 1), 20, 50),
}

@app.get("/events")
def list_events():
    return [
        {"id": event_id, "name": e.name, "date": e.event_date}
        for event_id, e in events.items()
    ]

@app.get("/events/{event_id}/seats")
def get_seats(event_id: int):
    if event_id not in events:
        raise HTTPException(status_code=404, detail="Event not found")
    event = events[event_id]

    available = event.get_available_seats()
    return [
        {"id": seat.id, "label": seat.label, "price": seat.price}
        for seat in available
    ]

@app.get("/")
def home():
    return {"message": "Ticket booking API is running"}