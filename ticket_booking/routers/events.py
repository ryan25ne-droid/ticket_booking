from fastapi import APIRouter, HTTPException, Depends
from database import get_connection
from authentication import require_admin

from datetime import date
from pydantic import BaseModel, Field

router = APIRouter()

class EventCreate(BaseModel):
    name: str = Field(min_length=1, max_length=150)
    event_date: date
    rows: int = Field(ge=1, le=26)
    seats_per_row: int = Field(ge=1, le=100)
    price: float = Field(gt=0)


# this function is for admin only
@router.post("/events", status_code=201)
def create_event(body: EventCreate, admin_id: int = Depends(require_admin)):
    if body.event_date < date.today():
        raise HTTPException(status_code=400, detail="Event date must be in the future")

    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("INSERT INTO events (name, event_date) VALUES (%s, %s)",
                        (body.name, body.event_date))
            event_id = cur.lastrowid

            seats = [
                (event_id, f"{chr(65 + r)}{n}", body.price)
                for r in range(body.rows)
                for n in range(1, body.seats_per_row + 1)
            ]
            cur.executemany(
                "INSERT INTO seats (event_id, label, price) VALUES (%s, %s, %s)", seats)
        conn.commit()
        return {"event_id": event_id, "seats_created": len(seats)}
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


@router.get("/events")
def list_events():
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT id, name, event_date FROM events")
            return cur.fetchall()
    finally:
        conn.close()


@router.get("/events/{event_id}/seats")
def get_seats(event_id: int):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT id FROM events WHERE id = %s", (event_id,))
            if cur.fetchone() is None:
                raise HTTPException(status_code=404, detail="Event not found")

            cur.execute(
                "SELECT id, label, price FROM seats "
                "WHERE event_id = %s AND is_booked = FALSE",
                (event_id,),
            )
            return cur.fetchall()
    finally:
        conn.close()