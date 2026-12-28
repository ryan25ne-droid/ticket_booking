from datetime import date
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from authentication import get_current_user
from database import get_connection

router = APIRouter()

class BookingRequest(BaseModel):
    event_id: int
    seat_id: int


@router.post("/bookings", status_code=201)
def create_booking(request: BookingRequest, user_id: int = Depends(get_current_user)):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT name, event_date FROM events WHERE id = %s",
                        (request.event_id,))
            event = cur.fetchone()
            if event is None:
                raise HTTPException(status_code=404, detail="Event not found")
            if event["event_date"] < date.today():
                raise HTTPException(status_code=400, detail="Event has already taken place")

            cur.execute(
                "SELECT id, label, price, is_booked FROM seats "
                "WHERE id = %s AND event_id = %s FOR UPDATE",
                (request.seat_id, request.event_id),
            )
            seat = cur.fetchone()
            if seat is None:
                raise HTTPException(status_code=404, detail="Seat not found")
            if seat["is_booked"]:
                raise HTTPException(status_code=409, detail="Seat is already booked")

            cur.execute("UPDATE seats SET is_booked = TRUE WHERE id = %s", (seat["id"],))
            cur.execute(
                "INSERT INTO bookings (user_id, seat_id) VALUES (%s, %s)",
                (user_id, seat["id"]),
            )
            booking_id = cur.lastrowid

        conn.commit()
        return {
            "booking_id": booking_id,
            "event": event["name"],
            "seat": seat["label"],
            "price": seat["price"],
        }
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


@router.delete("/bookings/{booking_id}")
def cancel_booking(booking_id: int, user_id: int = Depends(get_current_user)):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id, user_id, seat_id, is_cancelled FROM bookings "
                "WHERE id = %s FOR UPDATE",
                (booking_id,),
            )
            booking = cur.fetchone()
            if booking is None:
                raise HTTPException(status_code=404, detail="Booking not found")
            if booking["user_id"] != user_id:
                raise HTTPException(status_code=403, detail="You can only cancel your own bookings")
            if booking["is_cancelled"]:
                raise HTTPException(status_code=409, detail="Booking is already cancelled")

            cur.execute(
                "SELECT id, event_id FROM seats WHERE id = %s FOR UPDATE",
                (booking["seat_id"],),
            )
            seat = cur.fetchone()

            cur.execute("SELECT event_date FROM events WHERE id = %s", (seat["event_id"],))
            event = cur.fetchone()
            if event["event_date"] < date.today():
                raise HTTPException(status_code=400, detail="Event has already taken place")

            cur.execute("UPDATE bookings SET is_cancelled = TRUE WHERE id = %s", (booking_id,))
            cur.execute("UPDATE seats SET is_booked = FALSE WHERE id = %s", (seat["id"],))

        conn.commit()
        return {"message": "Booking cancelled"}
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


@router.get("/users/me/bookings")
def my_bookings(user_id: int = Depends(get_current_user)):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT b.id AS booking_id, e.name AS event, e.event_date AS date, "
                "       s.label AS seat, s.price, b.booked_at "
                "FROM bookings b "
                "JOIN seats s ON b.seat_id = s.id "
                "JOIN events e ON s.event_id = e.id "
                "WHERE b.user_id = %s AND b.is_cancelled = FALSE",
                (user_id,),
            )
            return cur.fetchall()
    finally:
        conn.close()