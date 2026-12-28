from fastapi import APIRouter, HTTPException
from database import get_connection

router = APIRouter()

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