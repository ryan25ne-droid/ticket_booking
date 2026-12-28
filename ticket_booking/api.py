from datetime import date
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from database import get_connection
import pymysql
from pydantic import BaseModel, EmailStr, Field
from pwdlib import PasswordHash

password_hasher = PasswordHash.recommended()        
app = FastAPI()

class RegisterRequest(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)

@app.post("/register", status_code=201)
def register(request: RegisterRequest):
    hashed = password_hasher.hash(request.password)

    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO users (name, email, password_hash) VALUES (%s, %s, %s)",
                (request.name, request.email, hashed))
            user_id = cur.lastrowid
        conn.commit()
        return {"id": user_id, "name": request.name, "email": request.email}
    except pymysql.err.IntegrityError:
        conn.rollback()
        raise HTTPException(status_code=409, detail="Email already registered")
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

class BookingRequest(BaseModel):
    user_id: int
    event_id: int
    seat_id: int
# If someone sends text instead of a number, or leaves a field out, FastAPI rejects the request automatically with a 422 error

@app.get("/")
def home():
    return {"message": "Ticket booking API is running"}

@app.get("/users")    
def list_users():
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT id, username FROM users")
            return cur.fetchall()
    finally:
        conn.close()

@app.get("/events")
def list_events():
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT id, name, event_date FROM events")
            return cur.fetchall()
    finally:
        conn.close()
# The try/finally guarantees the connection is closed even if something fails

@app.get("/events/{event_id}/seats")
def get_seats(event_id: int):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT id FROM events WHERE id = %s", (event_id,))
            if cur.fetchone() is None:
                raise HTTPException(status_code=404, detail="Event not found")

            cur.execute("SELECT id, label, price FROM seats "
                "WHERE event_id = %s AND is_booked = FALSE",
                (event_id,))
            return cur.fetchall()
    finally:
        conn.close()

''' 
1) %s with a tuple (event_id,). Hand the value to the database separately from the SQL text. Never build the query with an f-string like f"... WHERE id = {event_id}", as that opens the door to SQL injection, among the most common security bugs. The trailing comma in (event_id,) is required, since it's what makes it a tuple.
2) The 404 check runs first. Without it, a missing event would return an empty list, which looks the same as "event exists but is sold out 
'''

@app.get("/users/{user_id}/bookings")
def my_bookings(user_id: int):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT id FROM users WHERE id = %s", (user_id,))
            if cur.fetchone() is None:
                raise HTTPException(status_code=404, detail="User not found")

            cur.execute("SELECT b.id AS booking_id, e.name AS event, e.event_date AS date, "
                "s.label AS seat, s.price, b.booked_at "
                "FROM bookings b "
                "JOIN seats s ON b.seat_id = s.id "
                "JOIN events e ON s.event_id = e.id "
                "WHERE b.user_id = %s AND b.is_cancelled = FALSE",
                (user_id,))
            return cur.fetchall()
    finally:
        conn.close()

# This deals with concurrency problem, so most important part of the project

@app.post("/bookings", status_code=201)
def create_booking(request: BookingRequest):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT id FROM users WHERE id = %s", (request.user_id,))
            if cur.fetchone() is None:
                raise HTTPException(status_code=404, detail="User not found")

            cur.execute("SELECT name, event_date FROM events WHERE id = %s", (request.event_id,))
            event = cur.fetchone()
            if event is None:
                raise HTTPException(status_code=404, detail="Event not found")
            if event["event_date"] < date.today():
                raise HTTPException(status_code=400, detail="Event has already taken place")

# Lock this seat row until we commit or roll back using FOR UPDATE
            cur.execute("SELECT id, label, price, is_booked FROM seats "
                "WHERE id = %s AND event_id = %s FOR UPDATE", (request.seat_id, request.event_id))
            seat = cur.fetchone()
            if seat is None:
                raise HTTPException(status_code=404, detail="Seat not found")
            if seat["is_booked"]:
                raise HTTPException(status_code=409, detail="Seat is already booked")

            cur.execute("UPDATE seats SET is_booked = TRUE WHERE id = %s", (seat["id"],))
            cur.execute( "INSERT INTO bookings (user_id, seat_id) VALUES (%s, %s)",
 (request.user_id, seat["id"]))
            booking_id = cur.lastrowid

        conn.commit()
        return {
            "booking_id": booking_id, "event": event["name"], "seat": seat["label"], "price": seat["price"]}
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

@app.delete("/bookings/{booking_id}")
def cancel_booking(booking_id: int, user_id: int):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
# Lock the booking row
            cur.execute("SELECT id, user_id, seat_id, is_cancelled FROM bookings "
                "WHERE id = %s FOR UPDATE", (booking_id,))
            booking = cur.fetchone()
            if booking is None:
                raise HTTPException(status_code=404, detail="Booking not found")
            if booking["user_id"] != user_id:
                raise HTTPException(status_code=403, detail="You can only cancel your own bookings")
            if booking["is_cancelled"]:
                raise HTTPException(status_code=409, detail="Booking is already cancelled")

# Lock the seat row
            cur.execute("SELECT id, event_id FROM seats WHERE id = %s FOR UPDATE", (booking["seat_id"],))
            seat = cur.fetchone()

# Cancellation only allowed before the event date
            cur.execute("SELECT event_date FROM events WHERE id = %s", (seat["event_id"],))
            event = cur.fetchone()
            if event["event_date"] < date.today():
                raise HTTPException(status_code=400, detail="Event has already taken place")

# Change both rows, then commit together
            cur.execute("UPDATE bookings SET is_cancelled = TRUE WHERE id = %s", (booking_id,))
            cur.execute("UPDATE seats SET is_booked = FALSE WHERE id = %s", (seat["id"],))

        conn.commit()
        return {"message": "Booking cancelled"}
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()