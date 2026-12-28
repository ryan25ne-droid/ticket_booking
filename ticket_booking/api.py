from fastapi import FastAPI
import authentication as auth
from routers import events, bookings

app = FastAPI(title="Ticket Booking API")

app.include_router(auth.router)
app.include_router(events.router)
app.include_router(bookings.router)


@app.get("/")
def home():
    return {"message": "Ticket booking API is running"}